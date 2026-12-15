"""The SDNN scalar compare lowering must swap both the test and its operands."""
import pytest
import triton
import triton.language as tl
from triton._C import libtriton
from triton.backends.compiler import GPUTarget
from triton.compiler.compiler import ASTSource

pytestmark = pytest.mark.skipif(not hasattr(libtriton, "xpu"), reason="XPU build required")
INVERSE = dict(oeq="une", ogt="ule", oge="ult", olt="uge", ole="ugt", one="ueq", ord="uno")
INVERSE.update({v: k for k, v in INVERSE.items()})


@pytest.mark.parametrize("kind", ["f32", "f16", "bf16"])
@pytest.mark.parametrize("pred,inv", INVERSE.items())
def test_inverse_predicate(tmp_path, monkeypatch, kind, pred, inv):
    from triton.backends.xpu.compiler import XPUBackend
    text = f"""module {{
  tt.func public @guard(%x: tensor<1x1x{kind}>) -> tensor<1x1x{kind}> {{
    %zero = arith.constant dense<0.0> : tensor<1x1x{kind}>
    %one = arith.constant dense<1.0> : tensor<1x1x{kind}>
    %eq = arith.cmpf {pred}, %x, %zero : tensor<1x1x{kind}>
    %denom = arith.select %eq, %one, %x : tensor<1x1xi1>, tensor<1x1x{kind}>
    tt.return %denom : tensor<1x1x{kind}>
  }}
}}
"""
    path = tmp_path / "guard.ttir"
    path.write_text(text)
    ctx = libtriton.ir.context()
    libtriton.ir.load_dialects(ctx)
    XPUBackend(GPUTarget("cuda", 3, 1)).load_dialects(ctx)
    mod = libtriton.ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    libtriton.xpu.round_kl3_sdnn_to_bf16(mod)
    assert mod.verify()
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "check"))
    pm = libtriton.ir.pass_manager(ctx)
    libtriton.passes.common.add_cse(pm)
    pm.run(mod, "guard")
    ir = (tmp_path / "check.guard.repro.mlir").read_text()
    assert f"arith.cmpf {inv}," in ir
    line = next(x for x in ir.splitlines() if "arith.select" in x)
    assert line.split(",")[1].strip() == "%arg0"


@triton.jit
def _one_sum(src, dst, N: tl.constexpr):
    col = tl.arange(0, N)
    idx = tl.program_id(0) * N + col[None, :]
    x = tl.load(src + idx).to(tl.float32)
    s = tl.sum(x, 1, keep_dims=True)
    y = tl.where(s == 0., 1., s)
    tl.store(dst + idx, x / y)


@pytest.mark.parametrize("dtype", ["fp32", "fp16", "bf16"])
def test_row_guard_binary(dtype):
    src = ASTSource(_one_sum, {"src": "*" + dtype, "dst": "*fp32"}, constexprs={"N": 256})
    k = triton.compile(src, target=GPUTarget("cuda", 3, 1), options={"is_sdnn": True, "num_warps": 8, "num_stages": 1})
    assert k.metadata.is_sdnn and k.asm["xpubin"]
