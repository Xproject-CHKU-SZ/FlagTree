"""XPU per-core LM for scalar/vector boundaries. No device required."""
import re

import pytest

from triton._C.libtriton import ir, passes, xpu


def _boundary_ir(dtype, lanes, supplied):
    # The paired Scan uses 128 scalars per core, eight f32 or four f16 vectors.
    slots = 128 // lanes
    root = '%old = "triton_xpu.alloca"() <{size = 8192 : si64}> : () -> !lm' if supplied else ""
    unpack = ", %old" if supplied == "unpack" else ""
    pack = ", %old" if supplied == "pack" else ""
    return f"""
#scalar = #triton_xpu.cluster<{{sizePerCore = [128], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}}>
#vec = #triton_xpu.cluster<{{sizePerCore = [{slots}], coresPerGroup = [64], groupsPerCluster = [1], order = [0]}}>
!s = tensor<8192x{dtype}, #scalar>
!v = tensor<{8192 // lanes}xvector<{lanes}x{dtype}>, #vec>
!lm = tensor<8192x!tt.ptr<{dtype}, 0>, #scalar>
module attributes {{triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32}} {{
  tt.func public @boundary(%x: !v) {{
    {root}
    %zero = arith.constant 0 : index
    %one = arith.constant 1 : index
    %two = arith.constant 2 : index
    scf.for %i = %zero to %two step %one {{
      %a = "triton_xpu.unpack"(%x{unpack}) : (!v{", !lm" if unpack else ""}) -> !s
      %b = "triton_xpu.pack"(%a{pack}) : (!s{", !lm" if pack else ""}) -> !v
    }}
    tt.return
  }}
}}
"""


def _parse(path):
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(path), ctx)
    mod.context = ctx
    assert mod.verify()
    return mod


def _buffers(mod):
    roots, uses = set(), {}

    def visit(op):
        name = op.get_name()
        if name == "triton_xpu.alloca":
            roots.add(op.get_result(0).id())
        elif name in ("triton_xpu.pack", "triton_xpu.unpack"):
            uses[name.split(".")[1]] = op.get_operand(1).id() if op.get_num_operands() == 2 else None

    mod.walk(visit)
    return roots, uses


@pytest.mark.parametrize("dtype, lanes, nbytes", [("f32", 16, 512), ("f16", 32, 256)])
@pytest.mark.parametrize("supplied", [None, "pack", "unpack"])
def test_boundary_local_memory(tmp_path, dtype, lanes, nbytes, supplied):
    path = tmp_path / "boundary.ttxir"
    path.write_text(_boundary_ir(dtype, lanes, supplied))
    mod = _parse(path)
    _, before = _buffers(mod)
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_alloca_pass(pm, 128, 64)
    xpu.passes.ttxpuir.add_tritonxpu_memory_inplace_pass(pm, 128, 64)
    pm.run(mod, "test-boundary-alloca")
    assert mod.verify()
    roots, uses = _buffers(mod)
    assert len(roots) == 2
    assert roots == {uses["pack"], uses["unpack"]}
    if supplied:
        assert uses[supplied] == before[supplied]

    allocated = tmp_path / "allocated.ttxir"
    mod.create_location_snapshot(str(allocated))
    entry, loop, body = allocated.read_text().partition("scf.for")
    assert loop and '"triton_xpu.alloca"' not in body
    layout = re.search(r"(#\w+) = #triton_xpu\.cluster<\{sizePerCore = \[128\]", entry)[1]
    assert entry.count(f"size = 8192 : si64}}> : () -> tensor<8192x!tt.ptr<{dtype}, 0>, {layout}>") == 2

    pm = ir.pass_manager(mod.context)
    passes.convert.add_scf_to_cf(pm)
    xpu.passes.ttxpuir.add_allocate_xpu_shared_memory(pm)
    xpu.passes.ttxpuir.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    pm.run(mod, "test-boundary-llvm")
    assert mod.verify()
    llvm = tmp_path / "llvm.mlir"
    mod.create_location_snapshot(str(llvm))
    text = llvm.read_text()
    constants = dict(re.findall(r"(%\w+) = llvm\.mlir\.constant\((\d+) : i32\)", text))
    counts = re.findall(rf"llvm\.alloca (%\w+) x {dtype}\b", text)
    scalar_bytes = {"f32": 4, "f16": 2}[dtype]
    assert [int(constants[c]) * scalar_bytes for c in counts] == [nbytes, nbytes]
    assert [constants[m] for m in re.findall(r"llvm_xpu\.mfence (%\w+)", text)] == ["1", "1"]


@pytest.mark.parametrize("kind, src, dst", [("pack", "f32", "vector<1xf32>"), ("unpack", "vector<1xf32>", "f32")])
def test_non_tensor_boundary(tmp_path, kind, src, dst):
    # The dialect accepts bare scalar/vector forms. They have no per-core
    # tensor layout, so this pass must leave their operands alone.
    path = tmp_path / "scalar.ttxir"
    path.write_text(f"""
module attributes {{triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32}} {{
  tt.func public @probe(%x: {src}) {{
    %a = "triton_xpu.{kind}"(%x) : ({src}) -> {dst}
    tt.return
  }}
}}
""")
    mod = _parse(path)
    pm = ir.pass_manager(mod.context)
    xpu.passes.ttxpuir.add_tritonxpu_alloca_pass(pm, 128, 64)
    pm.run(mod, "test-non-tensor-boundary")
    assert mod.verify()
    assert _buffers(mod) == (set(), {kind: None})
