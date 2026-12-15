"""Check the three outputs of a masked, unit-weight Welford reduction on KL3."""
import pytest
import torch
import triton
import triton.language as tl
from triton._C import libtriton

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu") or not torch.cuda.is_available(),
                                reason="requires a visible XPU")


@triton.jit
def _merge(a, m2a, n, b, m2b, k):
    delta = b - a
    count = n + k
    ratio = tl.where(count == 0., 0., k / count)
    return a + delta * ratio, m2a + m2b + delta * delta * n * ratio, count


@triton.jit
def _row_moments(xp, yp, zp, cp, M: tl.constexpr, N: tl.constexpr, B: tl.constexpr, R: tl.constexpr,
                 NORMALIZE: tl.constexpr):
    row = tl.program_id(0) * R + tl.arange(0, R)
    col = tl.arange(0, B)
    mask = (row[:, None] < M) & (col[None, :] < N)
    idx = row[:, None] * B + col[None, :]
    x = tl.load(xp + idx, mask, other=0.).to(tl.float32)
    values = tl.where(mask, x, 0.)
    weights = tl.where(mask, 1., 0.)
    var0 = tl.full((R, B), 0., tl.float32)
    mean, m2, count = tl.reduce((values, var0, weights), 1, _merge)
    if NORMALIZE != 0:
        if NORMALIZE == 2:
            d = values - mean[:, None]
        else:
            d = x - mean[:, None]
        tl.store(yp + idx, d * tl.rsqrt(m2[:, None] / count[:, None] + 0.001), mask)
    else:
        tl.store(yp + row, mean)
        tl.store(zp + row, m2)
        tl.store(cp + row, count)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("height,width,rows,block", [(3, 255, 1, 256), (17, 205, 8, 256), (13, 256, 8, 256),
                                                     (9, 257, 4, 512), (29, 511, 16, 512),
                                                     (5, 2048, 1, 2048)])
@pytest.mark.parametrize("normalize", [0, 1, 2])
def test_sdnn_masked_unit_moments(dtype, height, width, rows, block, normalize):
    grid = triton.cdiv(height, rows) + 1
    capacity = grid * rows
    g = torch.Generator().manual_seed(517)
    for bias in (0, 128):
        x = (torch.randn((capacity, block), generator=g) + bias).to(dtype)
        ref = x[:height, :width].double()
        args = [x.cuda()]
        buffers = [torch.full((capacity * block + 128,), -997., dtype=torch.float32, device="cuda")
                   for _ in range(3)]
        _row_moments[(grid,)](*args, *buffers, height, width, block, rows, normalize,
                               is_sdnn=True, num_warps=8, num_stages=1)
        mean = ref.mean(dim=1, keepdim=True)
        centered = ref - mean
        m2 = centered.square().sum(dim=1)
        y, z, count = (t.cpu() for t in buffers)
        if normalize:
            out = y[:capacity * block].view(capacity, block)
            assert (out[height:] == -997.).all() and (out[:height, width:] == -997.).all()
            assert (y[capacity * block:] == -997.).all()
            expected = centered * torch.rsqrt(m2[:, None] / width + 0.001)
            values = args[0][:height, :width].contiguous().float()
            delta = values - values.mean(1, keepdim=True)
            eager = delta * torch.rsqrt(delta.square().mean(1, keepdim=True) + 0.001)
            torch.testing.assert_close(out[:height, :width].double(), expected, rtol=3e-4, atol=3e-4)
            torch.testing.assert_close(out[:height, :width], eager.cpu(), rtol=3e-4, atol=3e-4)
        else:
            torch.testing.assert_close(y[:height].double(), mean.flatten(), rtol=3e-4, atol=3e-4)
            torch.testing.assert_close(z[:height].double(), m2, rtol=3e-4, atol=3e-4)
            assert count[:height].tolist() == [width] * height
            for t in (y, z, count):
                assert (t[height:capacity] == 0).all()
                assert (t[capacity:] == -997.).all()
