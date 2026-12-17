import pytest
import torch
import triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor


@triton.jit
def _masked_tile(src, dst, n, R: tl.constexpr, C: tl.constexpr, DT: tl.constexpr, MODE: tl.constexpr):
    source = tle.gpu.alloc([R, C], dtype=DT, scope=tle.gpu.lmem)
    result = tle.gpu.alloc([R, C], dtype=tl.float32, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, R)[:, None], (R, C))
    cols = tl.broadcast_to(tl.arange(0, C)[None, :], (R, C))
    tle.gpu.copy(src, source, [R, C], [0, 0])
    source_ptr = tle.gpu.local_ptr(source, (rows, cols))
    result_ptr = tle.gpu.local_ptr(result, (rows, cols))
    keep = cols < n
    if MODE >= 1:
        keep = keep & (cols % 3 != 1)
    if MODE == 2:
        keep = keep & (rows % 2 == 0)
    values = tl.load(source_ptr, keep, other=-7.0)
    tl.store(result_ptr, values.to(tl.float32))
    tle.gpu.copy(result, dst, [R, C], [0, 0])


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize("n,mode,scalar", [(0, 0, False), (128, 0, False), (37, 0, False),
                                          (117, 1, False), (117, 1, True), (128, 2, False)])
def test_masked_local_load(dtype, n, mode, scalar):
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires P800 KL3")
    rows, cols = 64, 128
    host = (torch.arange(rows * cols).reshape(rows, cols) % 17 + 1).to(dtype)
    src = host.cuda()
    guarded = torch.full((rows + 2, cols), -137.0, dtype=torch.float32, device="cuda")
    tile = [rows, cols]
    _masked_tile[(1,)](TensorDescriptor.from_tensor(src, tile),
                       TensorDescriptor.from_tensor(guarded[1:-1], tile), n, rows, cols,
                       getattr(tl, str(dtype).split(".")[-1]), mode,
                       isCloseVectorization=scalar, num_warps=4, num_stages=1)
    r, c = torch.arange(rows)[:, None], torch.arange(cols)[None, :]
    keep = c < n
    if mode >= 1:
        keep = keep & (c % 3 != 1)
    if mode == 2:
        keep = keep & (r % 2 == 0)
    expected = torch.where(keep, host.float(), -7.0)
    assert torch.equal(src.cpu(), host)
    got = guarded.cpu()
    assert torch.equal(got[1:-1], expected)
    assert (got[[0, -1]] == -137.0).all()


@triton.jit
def _full_tile(src, dst, R: tl.constexpr, C: tl.constexpr, DT: tl.constexpr):
    source = tle.gpu.alloc([R, C], dtype=DT, scope=tle.gpu.lmem)
    result = tle.gpu.alloc([R, C], dtype=tl.float32, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, R)[:, None], (R, C))
    cols = tl.broadcast_to(tl.arange(0, C)[None, :], (R, C))
    tle.gpu.copy(src, source, [R, C], [0, 0])
    source_ptr = tle.gpu.local_ptr(source, (rows, cols))
    result_ptr = tle.gpu.local_ptr(result, (rows, cols))
    values = tl.load(source_ptr)
    tl.store(result_ptr, values.to(tl.float32))
    tle.gpu.copy(result, dst, [R, C], [0, 0])


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize("scalar",[False,True])
def test_unmasked_local_load(dtype,scalar):
    assert triton.runtime.driver.active.get_current_target().arch == 3
    rows, cols = 64, 128
    host = (torch.arange(rows * cols).reshape(rows, cols) % 17 + 1).to(dtype)
    src = host.cuda()
    guarded = torch.full((rows + 2, cols), -137.0, dtype=torch.float32, device="cuda")
    tile = [rows, cols]
    _full_tile[(1,)](TensorDescriptor.from_tensor(src, tile),
                       TensorDescriptor.from_tensor(guarded[1:-1], tile), rows, cols,
                       getattr(tl, str(dtype).split(".")[-1]),
                       is_sdnn=False,isCloseVectorization=scalar, num_warps=4, num_stages=1)
    expected = host.float()
    assert torch.equal(src.cpu(), host)
    got = guarded.cpu()
    assert torch.equal(got[1:-1], expected)
    assert (got[[0, -1]] == -137.0).all()
