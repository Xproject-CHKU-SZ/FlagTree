"""Numerical regressions for empty cores, row broadcasts and SDNN event pressure."""
import pytest
import torch
from torch._inductor.runtime import triton_helpers as th

import triton
import triton.language as tl
from triton._C import libtriton

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu") or not torch.cuda.is_available(),
                                reason="requires a visible XPU")
DTYPES = [torch.float32, torch.float16, torch.bfloat16]


@triton.jit
def _moments(src, mean, m2, count, N: tl.constexpr, B: tl.constexpr, HOLE: tl.constexpr):
    r = tl.program_id(0) + tl.arange(0, 1)
    c = tl.arange(0, B)[None, :]
    mu = tl.full((1, B), 0, tl.float32)
    var = tl.full((1, B), 0, tl.float32)
    n = tl.full((1, B), 0, tl.float32)
    for start in range(0, N, B):
        col = c + start
        active = (r[:, None] < 3) & (col < N)
        if HOLE:
            active = active & (col % 7 != 2)
        x = tl.load(src + r[:, None] * N + col, active, other=0.).to(tl.float32)
        a, b, k = th.welford_reduce(x, mu, var, n, start == 0)
        mu = tl.where(active, a, mu)
        var = tl.where(active, b, var)
        n = tl.where(active, k, n)
    avg, total, size = th.welford(mu, var, n, 1)
    tl.store(mean + r, avg, r < 3)
    tl.store(m2 + r, total, r < 3)
    tl.store(count + r, size, r < 3)


@pytest.mark.parametrize("dtype", DTYPES)
@pytest.mark.parametrize("block", [256, 512, 1024])
@pytest.mark.parametrize("hole", [False, True])
def test_empty_cores_are_neutral(dtype, block, hole):
    x = torch.randn((3, 257), generator=torch.Generator().manual_seed(217)).to(dtype)
    mask = torch.arange(257) % 7 != 2 if hole else torch.ones(257, dtype=torch.bool)
    ref = x[:, mask].double()
    mean, m2, count = [torch.full((3,), -1., device="cuda") for _ in range(3)]
    _moments[(3,)](x.cuda(), mean, m2, count, 257, block, hole, num_warps=4, num_stages=1, is_sdnn=False)
    assert count.cpu().tolist() == [ref.shape[1]] * 3
    torch.testing.assert_close(mean.cpu().double(), ref.mean(1), atol=3e-4, rtol=3e-4)
    variance_sum = (ref - ref.mean(1, keepdim=True)).square().sum(1)
    torch.testing.assert_close(m2.cpu().double(), variance_sum, atol=3e-4, rtol=3e-4)


@triton.jit
def _affine(src, weight, bias, dst, width, N: tl.constexpr, R: tl.constexpr, MODE: tl.constexpr):
    r = tl.program_id(0) * R + tl.arange(0, R)
    acc = tl.zeros((R, 256), tl.float32)
    sq = tl.zeros((R, 256), tl.float32)
    for start in range(0, width, 256):
        c = start + tl.arange(0, 256)
        x = tl.load(src + r[:, None] * width + c[None, :]).to(tl.float32)
        acc += x
        sq += x * x
    if MODE == 0:
        mean = tl.sum(acc, 1, keep_dims=True) / width
    else:
        mean = tl.sum(acc, 1, keep_dims=True) * (1. / N)
    if MODE == 1:
        second = tl.sum(sq, 1, keep_dims=True) * (1. / N)
    else:
        second = tl.sum(sq, 1, keep_dims=True) / width
    inv = 1. / tl.sqrt(second - mean * mean + 1.e-5)
    for start in range(0, width, 256):
        c = start + tl.arange(0, 256)
        i = r[:, None] * width + c[None, :]
        x = tl.load(src + i).to(tl.float32)
        w = tl.load(weight + c).to(tl.float32)[None, :]
        b = tl.load(bias + c).to(tl.float32)[None, :]
        tl.store(dst + i, (x - mean) * inv * w + b)


@pytest.mark.parametrize("dtype", DTYPES)
@pytest.mark.parametrize("rows,width", [(1, 2048), (16, 768), (16, 2048)])
@pytest.mark.parametrize("mode", [0, 1, 2])
def test_affine_row_tiles(dtype, rows, width, mode):
    g = torch.Generator().manual_seed(70 + width)
    args = [torch.randn(s, generator=g).to(dtype) for s in ((64, width), (width,), (width,))]
    x, w, b = (t.cuda() for t in args)
    out = torch.full((64, width), float("nan"), dtype=torch.float32, device="cuda")
    _affine[(64 // rows,)](x, w, b, out, width, width, rows, mode, num_warps=8, num_stages=1, is_sdnn=True)
    eager = torch.nn.functional.layer_norm(x.float(), (width,), w.float(), b.float(), 1.e-5)
    fp64 = torch.nn.functional.layer_norm(args[0].double(), (width,), args[1].double(), args[2].double(), 1.e-5)
    torch.testing.assert_close(out.cpu(), eager.cpu(), atol=3e-4, rtol=3e-4)
    torch.testing.assert_close(out.cpu().double(), fp64, atol=3e-4, rtol=3e-4)
