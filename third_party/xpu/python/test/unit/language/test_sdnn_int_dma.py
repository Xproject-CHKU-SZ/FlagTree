"""Exercise KL3 integer DMA without using floating-point data as a reference."""
import pytest
import torch
import triton
import triton.language as tl
from triton.runtime import driver


@pytest.fixture(autouse=True)
def _kl3():
    from triton.compiler.compiler import make_backend
    active = driver.active
    target = getattr(active, "get_current_target_inside", active.get_current_target)()
    if target.arch != 3 or make_backend(target).binary_ext != "xpubin":
        pytest.skip("requires KL3")


@triton.jit
def _integer_io(a, b, y, n, BLOCK: tl.constexpr, MASK: tl.constexpr, DO_ADD: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    if MASK:
        x = tl.load(a + i, i < n, 0)
        if DO_ADD:
            x = x + tl.load(b + i, i < n, 0)
        tl.store(y + i, x, i < n)
    else:
        x = tl.load(a + i)
        if DO_ADD:
            x = x + tl.load(b + i)
        tl.store(y + i, x)


@pytest.mark.parametrize("dtype", [torch.int32, torch.int16, torch.int8, torch.uint8, torch.int64])
@pytest.mark.parametrize("block", [128, 256, 1024])
@pytest.mark.parametrize("add", [False, True])
@pytest.mark.parametrize("masked", [False, True])
def test_integer_dma(dtype, block, add, masked):
    # Keep sums inside the type, and exercise values beyond exact float storage.
    high = torch.iinfo(dtype).max - 11
    low = torch.iinfo(dtype).min
    values = torch.tensor([low, high, 0, 1, high - 2, low + 3, 51, 13], dtype=dtype)
    for j, tail in enumerate([0, 1, block - 1] if masked else [0]):
        n = 2 * block - tail
        x = values.roll(j).repeat(block // 4)
        z = (torch.arange(x.numel()) % 9).to(dtype)
        expect = torch.full((2 * block + 16,), 22, dtype=dtype)
        y = expect.cuda()
        expect[:n] = (x + z if add else x)[:n]
        a, b = x.cuda(), z.cuda()
        k = _integer_io[(2,)](a, b, y, n, block, masked, add, is_sdnn=True)
        assert k.metadata.is_sdnn
        assert torch.equal(y.cpu(), expect)


@triton.jit
def _integer_rows(a, b, y, n, BLOCK: tl.constexpr, MASK: tl.constexpr, DO_ADD: tl.constexpr):
    i = tl.program_id(0) * 4 + tl.arange(0, 4)
    j = tl.arange(0, BLOCK)
    idx = i[:, None] * n + j[None, :]
    if MASK:
        x = tl.load(a + idx, j[None, :] < n, 0)
        if DO_ADD:
            x = x + tl.load(b + idx, j[None, :] < n, 0)
        tl.store(y + idx, x, j[None, :] < n)
    else:
        x = tl.load(a + idx)
        if DO_ADD:
            x = x + tl.load(b + idx)
        tl.store(y + idx, x)


@pytest.mark.parametrize("block", [64, 128, 256])
@pytest.mark.parametrize("add", [False, True])
@pytest.mark.parametrize("masked", [False, True])
def test_integer_row_dma(block, add, masked):
    # A carry, a borrow, and values on either side of the float mantissa.
    values = torch.tensor([2**32 - 1, -(2**32), 2**60 + 5, -(2**61) + 3,
                           2**55 - 1, -1, 2**31, 0], dtype=torch.int64)
    for n in ([block, block - 1, block // 2 + 1] if masked else [block]):
        x = values.repeat(block)
        z = torch.tensor([3, -1, -5, 6, 9, 2, 1, -2], dtype=torch.int64).repeat(block)
        ref = torch.full((8 * block + 16,), 21, dtype=torch.int64)
        y = ref.cuda()
        ref[:8 * n] = (x + z if add else x)[:8 * n]
        a, b = x.cuda(), z.cuda()
        k = _integer_rows[(2,)](a, b, y, n, block, masked, add, is_sdnn=True)
        assert k.metadata.is_sdnn
        assert torch.equal(y.cpu(), ref)


@triton.jit
def _mixed_integer(a, b, out, n, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    x = tl.load(a + i, i < n, other=-1)
    z = tl.load(b + i, i < n, other=0)
    tl.store(out + i, x + z.to(tl.int64), i < n)


@pytest.mark.parametrize("offset", [0, 1, 3])
@pytest.mark.parametrize("dtype", [torch.int8, torch.int16, torch.int32, torch.int64])
def test_mixed_integer_dma(dtype, offset):
    for n in [255, 256, 413]:
        i = torch.arange(n + 8)
        x = (i * 13 + 2**43) * (1 - 2 * (i % 2))
        z = (i % 17 - 9).to(dtype)
        ref = torch.full_like(x, -111)
        a, b, y = x.cuda(), z.cuda(), ref.cuda()
        end = offset + n
        ref[offset:end] = x[offset:end] + z[offset:end]
        k = _mixed_integer[(2,)](a[offset:], b[offset:], y[offset:], n, 256, is_sdnn=True)
        assert k.metadata.is_sdnn
        assert torch.equal(y.cpu(), ref)
