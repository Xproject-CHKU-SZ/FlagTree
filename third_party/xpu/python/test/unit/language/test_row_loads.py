"""KL3 tests for vector rows and independent predicated reads."""
import pytest
import torch
import triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource


@triton.jit
def _masked_rows(x, flags, out, rows, WIDTH: tl.constexpr, COLS: tl.constexpr, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    j = tl.arange(0, COLS)[None, :]
    live = (i < rows) & (j < WIDTH)
    v = tl.load(x + i * WIDTH + j, live, 0.).to(tl.float32)
    key = tl.load(flags + i // 13 * WIDTH + j, live, 0)
    scores = v + tl.where(key != 0, 0., -10000.)
    m = tl.max(tl.where(live, scores, -float('inf')), 1)
    num = tl.exp(scores - m[:, None])
    total = tl.sum(tl.where(live, num, 0.), 1)
    tl.store(out + i * COLS + j, num / total[:, None], live)


@triton.jit
def _separate(x, a, b, n, MODE: tl.constexpr, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    live = i < n
    first = i % 4 < 2
    if MODE == 0:
        second = i % 4 >= 2
    elif MODE == 1:
        second = i % 4 != 0
    else:
        second = i % 4 < 2
    v0 = tl.load(x + i, first & live, other=-3.)
    if MODE == 2:
        v1 = tl.load(x + i, second & live, other=7.)
    else:
        v1 = tl.load(x + i, second & live, other=-3.)
    tl.store(a + i, v0, live)
    tl.store(b + i, v1, live)


def _compile(fn, signature, constants):
    src = ASTSource(fn, signature=signature, constexprs=constants,
                    attrs={(i,): [('tt.divisibility', 16)] for i in range(3)})
    binary = triton.compile(src, target=GPUTarget('cuda', 3, 1),
                            options=dict(is_sdnn=False, num_warps=4, num_stages=1, buffer_size_limit=256))
    assert bytes(binary.asm['elf'])[:4] == b'\x7fELF'


@pytest.mark.parametrize('dtype', ['fp16', 'bf16', 'fp32'])
@pytest.mark.parametrize('width,block', [(7, 128), (15, 64), (15, 128), (15, 256), (16, 128), (17, 128), (32, 128)])
def test_short_row_binary(dtype, width, block):
    _compile(_masked_rows, dict(x='*' + dtype, flags='*i64', out='*' + dtype, rows='i32'),
             dict(WIDTH=width, COLS=triton.next_power_of_2(width), BLOCK=block))


@pytest.mark.parametrize('dtype', ['fp16', 'bf16', 'fp32'])
@pytest.mark.parametrize('mode', [0, 1, 2, 3])
def test_predicated_binary(dtype, mode):
    _compile(_separate, dict(x='*' + dtype, a='*' + dtype, b='*' + dtype, n='i32'), dict(MODE=mode, BLOCK=1024))


def _kl3():
    if not torch.cuda.is_available():
        pytest.skip('KL3 device required for execution')
    target = triton.runtime.driver.active.get_current_target()
    if target.arch != 3 or target.warp_size != 1:
        pytest.skip('KL3 device required for execution')


@pytest.mark.parametrize('dtype', [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize('mode', [0, 1, 2, 3])
def test_predicated_values(dtype, mode):
    _kl3()
    n = 2049
    i = torch.arange(n)
    v = (i % 61 + 1).to(dtype)
    x = v.cuda()
    a = torch.full((n + 17,), -9., dtype=dtype, device='cuda')
    b = torch.full_like(a, -9.)
    _separate[(triton.cdiv(n, 1024),)](x, a, b, n, mode, 1024)
    first = i % 4 < 2
    second = [~first, i % 4 != 0, first, first][mode]
    for got, pred, fill in ((a, first, -3.), (b, second, 7. if mode == 2 else -3.)):
        ref = torch.full((n + 17,), -9., dtype=dtype)
        ref[:n] = torch.where(pred, v, fill)
        torch.testing.assert_close(got.cpu(), ref, atol=0, rtol=0)


@pytest.mark.parametrize('dtype', [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize('width,block', [(15, 128), (15, 256), (17, 128)])
def test_short_row_values(dtype, width, block):
    _kl3()
    rows = 389
    cols = triton.next_power_of_2(width)
    x = ((torch.arange(rows * width) % 29 - 14) / 8.).reshape(rows, width).to(dtype)
    flags = torch.arange(triton.cdiv(rows, 13) * width).reshape(-1, width) % 3
    result = torch.full((rows, cols), -7., dtype=dtype, device='cuda')
    _masked_rows[(triton.cdiv(rows, block),)](x.cuda(), flags.cuda(), result, rows, width, cols, block)
    actual = result.cpu()
    valid = flags[torch.arange(rows) // 13] != 0
    ref = torch.softmax(x.double() + torch.where(valid, 0., -10000.), -1).to(dtype)
    tol = max(torch.finfo(dtype).eps, 1e-6)
    torch.testing.assert_close(actual[:, :width], ref, atol=tol, rtol=tol)
    assert torch.all(actual[:, width:] == -7.)
