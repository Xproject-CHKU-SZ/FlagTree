"""KL3 public unary minus is an exact bit operation, including masked tails."""
import pytest
import torch
import triton
import triton.language as tl


@triton.jit
def sign_word_kernel(x, y, n, B: tl.constexpr, WIDTH: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    a = tl.load(x + i, i < n, 0.)
    if WIDTH == 16:
        b = (a.to(tl.int16, bitcast=True) ^ (-32768)).to(tl.int16).to(a.dtype, bitcast=True)
    elif WIDTH == 32:
        b = (a.to(tl.int32, bitcast=True) ^ (-2147483648)).to(a.dtype, bitcast=True)
    else:
        b = -a
    tl.store(y + i, b, i < n)


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize("sdnn", [False, True])
@pytest.mark.parametrize("block,tail,explicit", [(256, 13, False), (8192, 13, False), (1024, 0, True),
                                                 (1024, 0, False)])
def test_sign_word_exact(dtype, sdnn, block, tail, explicit):
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires KL3")
    if dtype == torch.float32:
        high = torch.arange(65536, dtype=torch.int64)[:, None] << 16
        words = (high | torch.tensor([0, 1, 0x7fff, 0x8000, 0x8001, 0xffff])).int().flatten()
        width = 32
    else:
        words = torch.arange(65536, dtype=torch.int32).short()
        width = 16
    x = words.view(dtype).cuda()
    y = torch.full_like(x, -992.)
    n = words.numel() - tail
    result = sign_word_kernel[(triton.cdiv(n, block), )](x, y, n, block, width if explicit else 0, is_sdnn=sdnn,
                                                         num_warps=8, num_stages=1)
    assert bool(result.metadata.is_sdnn) == sdnn
    got = y.cpu()
    assert torch.equal(x.cpu().view(words.dtype), words)
    assert torch.equal(got[:n].view(words.dtype), words[:n] ^ (-(1 << (width - 1))))
    assert (got[n:] == -992.).all()


@triton.jit
def stored_power_kernel(x, y, BASE2: tl.constexpr):
    i = tl.program_id(0) * 256 + tl.arange(0, 256)
    a = tl.load(x + i).to(tl.float32)
    if BASE2:
        b = tl.math.exp2(a)
    else:
        b = tl.exp(a)
    tl.store(y + i, b)


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize("window", [":0", "-10:5", "-80:80"])
@pytest.mark.parametrize("base2", [False, True])
def test_sdnn_stored_power_window(dtype, window, base2):
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires KL3")
    lo, hi = (-80., 80.) if window == "-80:80" else (-10., 5.)
    raw = torch.linspace(lo, hi, 3072).to(dtype)
    raw[:4] = torch.tensor([-1., 0., 1., 5.], dtype=dtype)
    x = raw.cuda()
    y = torch.full_like(x, -992., dtype=torch.float32)
    compiled = stored_power_kernel[(12, )](x, y, base2, is_sdnn=True, num_stages=1, num_warps=8, exp_range=window)
    assert compiled.metadata.is_sdnn
    fn = torch.exp2 if base2 else torch.exp
    assert torch.equal(x.cpu(), raw)
    torch.testing.assert_close(y.cpu(), fn(x.float()).cpu(), atol=3e-4, rtol=3e-4)
    torch.testing.assert_close(y.cpu().double(), fn(raw.double()), atol=3e-4, rtol=3e-4)
