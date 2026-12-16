"""Compile the public KL3 math calls without executing the old scalar FP16 kernel."""
import pytest
import triton
import triton.language as tl
from triton.language.extra.xpu import libdevice
from triton.compiler import ASTSource
from triton.backends.compiler import GPUTarget

@triton.jit
def _math(x, y, ERF: tl.constexpr):
    i = tl.arange(0, 1024)
    a = tl.load(x + i)
    if ERF:
        b = libdevice.erf(a)
    else:
        b = libdevice.tanh(a)
    tl.store(y + i, b)

@pytest.mark.parametrize("dtype", ["fp16","bf16","fp32"])
@pytest.mark.parametrize("erf", [True,False])
def test_kl3_math_overloads(dtype, erf):
    src = ASTSource(_math, signature={"x":"*"+dtype, "y":"*"+dtype}, constexprs={"ERF":erf})
    k = triton.compile(src, target=GPUTarget("cuda",3,1), options={"is_sdnn":False})
    assert k.asm["xpubin"]
