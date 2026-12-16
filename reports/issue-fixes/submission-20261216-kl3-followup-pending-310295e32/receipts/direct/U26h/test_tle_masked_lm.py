"""KL3 regression for a synchronous descriptor copy followed by a masked LM update."""
import pytest
import torch
import triton
import triton.experimental.tle.language as tle
import triton.language as tl
from triton.tools.tensor_descriptor import TensorDescriptor


@triton.jit
def _masked_lm_rows(desc, out, WIDTH: tl.constexpr, VALID: tl.constexpr, STORE: tl.constexpr):
    buf = tle.gpu.alloc([8, WIDTH], dtype=desc.dtype, scope=tle.gpu.lmem)
    rows = tl.broadcast_to(tl.arange(0, 8)[:, None], (8, WIDTH))
    cols = tl.broadcast_to(tl.arange(0, WIDTH)[None, :], (8, WIDTH))
    ptr = tle.gpu.local_ptr(buf, (rows, cols))
    tl.store(ptr, tl.full((8, WIDTH), 7, tl.float32).to(desc.dtype))
    tle.gpu.copy(desc, buf, [8, WIDTH], [0, 0])
    if STORE:
        tl.store(ptr, tl.full((8, WIDTH), 0, tl.float32).to(desc.dtype), mask=cols >= VALID)
    values = tl.load(ptr)
    if not STORE:
        values = tl.where(cols < VALID, values, 0.0)
    tl.store(out + tl.arange(0, 8), tl.sum(values.to(tl.float32), 1))


@pytest.mark.parametrize("width", [128, 256, 512])
@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16], ids=["fp16", "bf16"])
@pytest.mark.parametrize("tail", [3, 17])
@pytest.mark.parametrize("store", [False, True], ids=["select", "masked_store"])
def test_masked_lm_rows(width, dtype, tail, store):
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("Requires KL3")
    valid = width - tail
    x = torch.empty((8, width), dtype=dtype, device="cuda")
    desc = TensorDescriptor.from_tensor(x, [8, width])
    indices = torch.arange(8 * width).reshape(8, width)
    for shift in (0, 11, 29):
        host = ((indices * 13 + shift) % 61 - 30).to(dtype)
        host[:, valid:] = 19
        x.copy_(host)
        y = torch.full((72,), -137., dtype=torch.float32, device="cuda")
        _masked_lm_rows[(1,)](desc, y[32:40], width, valid, store, num_warps=4, num_stages=1, is_sdnn=False)
        result = y.cpu()
        assert torch.equal(x.cpu(), host)
        assert (result[:32] == -137).all() and (result[40:] == -137).all()
        torch.testing.assert_close(result[32:40], host[:, :valid].float().sum(1), atol=0, rtol=0)
