"""Compile the three independent SDNN row contracts with the packaged device library."""
import pytest
import triton
import triton.language as tl
from triton._C import libtriton
from triton.backends.compiler import GPUTarget
from triton.compiler.compiler import ASTSource

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU build required")


@triton.jit
def _row_norm(src, dst, R: tl.constexpr, KEEP: tl.constexpr):
    row = tl.program_id(0) * R + tl.arange(0, R)
    i = row[:, None] * 1024 + tl.arange(0, 1024)[None, :]
    x = tl.load(src + i).to(tl.float32)
    if KEEP:
        d = x - tl.sum(x, 1, keep_dims=True) / 1024
        v = tl.sum(d * d, 1, keep_dims=True) / 1024
    else:
        d = x - (tl.sum(x, 1) / 1024)[:, None]
        v = (tl.sum(d * d, 1) / 1024)[:, None]
    tl.store(dst + i, d * tl.rsqrt(v + 0.001))


@triton.jit
def _shared_row(src, dst, R: tl.constexpr, MODE: tl.constexpr):
    row = tl.program_id(0) * R + tl.arange(0, R)
    i = row[:, None] * 256 + tl.arange(0, 256)[None, :]
    x = tl.load(src + i)
    if MODE:
        y = x.to(tl.float32) + (x * x).to(tl.float32)
    else:
        y = x.to(tl.float32)
    tl.store(dst + row[:, None], tl.sum(y, 1)[:, None])


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16"])
@pytest.mark.parametrize("rows", [1, 16])
@pytest.mark.parametrize("mode", [0, 1, 2, 3])
def test_sdnn_row_contract(dtype, rows, mode):
    if mode < 2:
        fn, params = _row_norm, {"R": rows, "KEEP": bool(mode)}
    else:
        fn, params = _shared_row, {"R": rows, "MODE": mode - 2}
    attrs = {(i,): [("tt.divisibility", 16)] for i in (0, 1)}
    src = ASTSource(fn, {"src": "*" + dtype, "dst": "*fp32"}, constexprs=params, attrs=attrs)
    obj = triton.compile(src, target=GPUTarget("cuda", 3, 1),
                         options={"is_sdnn": True, "num_warps": 8, "num_stages": 1})
    assert obj.metadata.is_sdnn
    assert obj.asm["xpubin"]
