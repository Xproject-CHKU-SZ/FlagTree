"""Standalone KL3 witness for the two FP32 sums. No model, assets or F06 imports."""
import torch
import pytest
import triton
import triton.language as tl

@triton.jit
def _pool(values, masks, top, bottom, width: tl.constexpr, XBLOCK: tl.constexpr, RBLOCK: tl.constexpr):
    xindex = tl.program_id(0) * XBLOCK + tl.arange(0, XBLOCK)[:, None]
    r = tl.arange(0, RBLOCK)[None, :]
    lane = xindex % 384
    batch = xindex // 384
    valid = r < width
    m = tl.load(masks + batch * width + r, valid, other=0).to(tl.float32)
    x = tl.load(values + batch * (width * 384) + lane + r * 384, valid, other=0.).to(tl.float32)
    s = tl.sum(tl.where(valid, x * m, 0.), 1)
    n = tl.sum(tl.where(valid, m, 0.), 1)
    tl.store(top + tl.reshape(xindex, (XBLOCK,)), s)
    tl.store(bottom + tl.reshape(xindex, (XBLOCK,)), n)

@pytest.mark.parametrize("N", [13, 18])
@pytest.mark.parametrize("block", [32, 128])
@pytest.mark.parametrize("dtype", [torch.float16,torch.bfloat16])
def test_masked_pool(N, block, dtype):
    gen = torch.Generator().manual_seed(158 + N)
    x = torch.randn(16, N, 384, generator=gen).to(dtype)
    m = torch.randint(0, 2, (16, N), generator=gen, dtype=torch.int64)
    num = torch.full((16 * 384 + 4096,), -797., device="cpu")
    den = torch.full_like(num, -797.)
    grid = (16 * 384 // block,)
    xx, mm = x.clone(), m.clone()
    args = (xx, mm, num, den, N, block, triton.next_power_of_2(N))
    if N > 32:
        image = _pool.warmup(*args, grid=grid)
        assert image.asm["xpubin"]
        return
    _pool[grid](*args)
    assert torch.equal(x,xx.cpu()) and torch.equal(m,mm.cpu())
    ref = (x.double() * m.unsqueeze(-1)).sum(1)
    count = m.sum(1,keepdim=True).expand_as(ref)
    assert (num[6144:].cpu() == -797.).all() and (den[6144:].cpu() == -797.).all()
    a, b = num[:6144].cpu().view_as(ref), den[:6144].cpu().view_as(ref)
    bad = int(((abs(a - ref) > 3e-4 + 3e-4 * abs(ref)) | ~torch.isfinite(a)).sum())
    wrong = int((b != count).sum())
    assert (bad, wrong) == (0, 0), (bad, wrong)
