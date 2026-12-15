"""An XPU scalar -0.0 must survive both compile-time splats and warm JIT lookup."""
import pytest
import torch
import triton
import triton.language as tl
from triton import knobs
from triton.runtime import driver


@triton.jit
def _signed_constant(dst, value: tl.constexpr, dtype: tl.constexpr):
    i = tl.program_id(0) * 256 + tl.arange(0, 256)
    tl.store(dst + i, tl.full((256,), value, dtype))


@pytest.mark.parametrize("dtype,sdnn", [(torch.float32, False), (torch.float16, False), (torch.bfloat16, False),
                                        (torch.int32, False), (torch.float32, True), (torch.float16, True)])
@pytest.mark.parametrize("first", [0., -0.])
def test_float_zero_sign(dtype, sdnn, first):
    from triton.compiler.compiler import make_backend
    active = driver.active
    target = getattr(active, "get_current_target_inside", active.get_current_target)()
    if make_backend(target).binary_ext != "xpubin":
        pytest.skip("XPU scalar constant lowering")
    _signed_constant.device_caches.clear()
    proxy = _signed_constant[(2,)]
    dt = getattr(tl, str(dtype).split(".")[-1])
    for i, value in enumerate((first, -first, first, -first, 2, -7, 0)):
        dst = torch.full((512,), -99, dtype=dtype, device="cuda")
        with knobs.runtime.scope():
            knobs.runtime.disable_launch_fast_path = i in (2, 3)
            kernel = proxy(dst, value, dt, is_sdnn=sdnn)
        assert repr(kernel.src.constants[(1,)]) == repr(value)
        ref = torch.full((512,), value, dtype=dtype)
        assert torch.equal(dst.cpu().view(torch.uint8), ref.view(torch.uint8))
