"""Tensor arith.bitcast in imported TTIR has the same semantics as tt.bitcast."""
import pytest
import triton
from triton._C import libtriton
from triton.backends.compiler import GPUTarget

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU build required")


def _input(dtype, bits, n, op):
    arrow = "to" if op == "arith.bitcast" else "->"
    sign = -(1 << (bits - 1))
    return f"""module {{
  tt.func public @flip(%x: !tt.ptr<{dtype}>, %y: !tt.ptr<{dtype}>) {{
    %r = tt.make_range {{end = {n} : i32, start = 0 : i32}} : tensor<{n}xi32>
    %a = tt.splat %x : !tt.ptr<{dtype}> -> tensor<{n}x!tt.ptr<{dtype}>>
    %b = tt.splat %y : !tt.ptr<{dtype}> -> tensor<{n}x!tt.ptr<{dtype}>>
    %p = tt.addptr %a, %r : tensor<{n}x!tt.ptr<{dtype}>>, tensor<{n}xi32>
    %q = tt.addptr %b, %r : tensor<{n}x!tt.ptr<{dtype}>>, tensor<{n}xi32>
    %v = tt.load %p : tensor<{n}x!tt.ptr<{dtype}>>
    %s = arith.constant dense<{sign}> : tensor<{n}xi{bits}>
    %w = {op} %v : tensor<{n}x{dtype}> {arrow} tensor<{n}xi{bits}>
    %k = arith.xori %s, %w : tensor<{n}xi{bits}>
    %out = {op} %k : tensor<{n}xi{bits}> {arrow} tensor<{n}x{dtype}>
    tt.store %q, %out : tensor<{n}x!tt.ptr<{dtype}>>
    tt.return
  }}
}}
"""


@pytest.mark.parametrize("dtype,bits", [("f32", 32), ("f16", 16), ("bf16", 16)])
@pytest.mark.parametrize("n", [128, 1024])
def test_tensor_bitcast(tmp_path, dtype, bits, n):
    binaries = []
    for op in ("arith.bitcast", "tt.bitcast"):
        path = tmp_path / "flip.ttir"
        path.write_text(_input(dtype, bits, n, op))
        k = triton.compile(str(path), target=GPUTarget("cuda", 3, 1),
                           options={"is_sdnn": False, "num_warps": 8, "num_stages": 1})
        assert not k.metadata.is_sdnn and k.asm["xpubin"]
        binaries.append(bytes(k.asm["xpubin"]))
    assert binaries[0] == binaries[1]
