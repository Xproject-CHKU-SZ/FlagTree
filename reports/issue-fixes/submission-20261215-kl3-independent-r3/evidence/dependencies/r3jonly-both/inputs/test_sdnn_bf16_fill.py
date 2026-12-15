"""KL3 must transport BF16 fill values as words, including on partially filled tiles."""
import pytest
import torch

import triton
import triton.language as tl
from triton._C import libtriton


@triton.jit
def _fill(dst, V: tl.constexpr, DT: tl.constexpr, B: tl.constexpr, MODE: tl.constexpr):
    lane = tl.arange(0, B)
    i = tl.program_id(0) * B + lane
    x = tl.full((B,), V, DT)
    if MODE == 0:
        tl.store(dst + i, x)
    elif MODE == 1:
        tl.store(dst + i, x, i < B * 2 - 13)
    else:
        tl.store(dst + i, x, lane < B - 7)


@triton.jit
def _independent_fill(dst, a, other, V: tl.constexpr, B: tl.constexpr):
    i = tl.program_id(0) * B + tl.arange(0, B)
    x = tl.load(a + i).to(tl.float32)
    tl.store(other + i, x * 2.)
    tl.store(dst + i, tl.full((B,), V, tl.bfloat16))


@pytest.mark.skipif(not hasattr(libtriton, "xpu") or not torch.cuda.is_available(), reason="requires a visible XPU")
@pytest.mark.parametrize("dtype", [torch.bfloat16, torch.float16, torch.float32])
@pytest.mark.parametrize("mode", [0, 1, 2])
def test_sdnn_fill_bits(dtype, mode):
    block = 256
    lane = torch.arange(2 * block)
    mask = [lane < 2 * block, lane < 2 * block - 13, (lane % block) < block - 7][mode]
    for value in (0., -0., 1., 2., -7., 1.e-9, -1.e-9, 1.00390625, 1.01171875, 0.):
        reference = torch.full((2 * block + 32,), 39., dtype=dtype)
        dst = reference.cuda()
        reference[:2 * block][mask] = value
        k = _fill[(2,)](dst, value, getattr(tl, str(dtype).split(".")[-1]), block, mode, is_sdnn=True)
        assert k.metadata.is_sdnn
        assert torch.equal(dst.cpu().view(torch.uint8), reference.view(torch.uint8))


@pytest.mark.skipif(not hasattr(libtriton, "xpu") or not torch.cuda.is_available(), reason="requires a visible XPU")
@pytest.mark.parametrize("dtype", [torch.bfloat16, torch.float16, torch.float32])
def test_sdnn_fill_keeps_independent_math(dtype):
    x = torch.linspace(-3., 3., 512, dtype=dtype)
    out = torch.empty_like(x, device="cuda")
    dst = torch.empty_like(out, dtype=torch.bfloat16)
    for value in (-0., 2., -7.):
        k = _independent_fill[(2,)](dst, x.cuda(), out, value, 256, is_sdnn=True)
        assert k.metadata.is_sdnn
        ref = torch.full((512,), value, dtype=torch.bfloat16)
        assert torch.equal(dst.cpu().view(torch.uint8), ref.view(torch.uint8))
        assert torch.equal(out.cpu(), x * 2)
