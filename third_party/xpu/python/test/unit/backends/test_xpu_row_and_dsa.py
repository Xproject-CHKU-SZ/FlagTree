"""The local cluster API must not reinterpret opaque SDNN memory."""
import pytest

import triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton._C import libtriton
from triton.backends.compiler import GPUTarget
from triton.compiler.compiler import ASTSource

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU build required")


@triton.jit
def _indexed_buffer(src, dst, R: tl.constexpr, C: tl.constexpr, DT: tl.constexpr, USE_DSA: tl.constexpr):
    rows = tl.broadcast_to(tl.arange(0, R)[:, None], (R, C))
    cols = tl.broadcast_to(tl.arange(0, C)[None, :], (R, C))
    if USE_DSA:
        tile = tle.dsa.alloc([R, C], DT, scope=tle.dsa.local)
        ptr = tle.dsa.local_ptr(tile, (rows, cols))
    else:
        tile = tle.gpu.alloc([R, C], DT, scope=tle.gpu.lmem)
        ptr = tle.gpu.local_ptr(tile, (rows, cols))
    row = tl.program_id(0) * R
    tle.gpu.copy(src, tile, [R, C], [row, 0])
    v = tl.load(ptr)
    tl.store(ptr, v + v)
    tle.gpu.copy(tile, dst, [R, C], [row, 0])


@triton.jit
def _sdnn_buffer(src, dst, DT: tl.constexpr, PTR: tl.constexpr):
    r = tl.arange(0, 16)[:, None]
    c = tl.arange(0, 128)[None, :]
    i = r * 128 + c
    buf = tle.dsa.alloc([16, 128], DT, tle.dsa.UNI_SRAM)
    tle.dsa.copy(src + i, buf)
    if PTR:
        p = tle.dsa.local_ptr(buf, (tl.broadcast_to(r, (16, 128)), tl.broadcast_to(c, (16, 128))))
        tl.store(dst + i, tl.load(p))
    else:
        tle.dsa.copy(buf, dst + i)


def _compile(fn, types, constants, sdnn):
    obj = triton.compile(ASTSource(fn, types, constexprs=constants), target=GPUTarget("cuda", 3, 1),
                         options={"is_sdnn": sdnn, "num_stages": 1, "num_warps": 8})
    assert obj.metadata.is_sdnn == sdnn
    assert obj.asm["xpubin"]


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16", "i32"])
@pytest.mark.parametrize("columns", [16, 128])
@pytest.mark.parametrize("use_dsa", [False, True])
def test_cluster_local_pointer(dtype, columns, use_dsa):
    desc = f"tensordesc<{dtype}[64, {columns}]>"
    ty = {"fp32": tl.float32, "fp16": tl.float16, "bf16": tl.bfloat16, "i32": tl.int32}[dtype]
    _compile(_indexed_buffer, {"src": desc, "dst": desc},
             {"R": 64, "C": columns, "DT": ty, "USE_DSA": use_dsa}, False)


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16"])
def test_sdnn_buffer_stays_opaque(dtype):
    types = {"src": "*" + dtype, "dst": "*" + dtype}
    ty = {"fp32": tl.float32, "fp16": tl.float16, "bf16": tl.bfloat16}[dtype]
    _compile(_sdnn_buffer, types, {"DT": ty, "PTR": False}, True)
    with pytest.raises(triton.compiler.errors.CompilationError) as exc:
        _compile(_sdnn_buffer, types, {"DT": ty, "PTR": True}, True)
    assert "SDNN buffers" in (str(exc.value) + str(exc.value.__cause__))
