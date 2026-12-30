"""XPU LoopGrid and device-call ABI checks. No launcher or device required."""
import re

import pytest

from triton._C.libtriton import ir, passes, xpu


# Two calls to a leaf, one query shared with its caller, and an unrelated
# helper. An unconditional addition of grid arguments breaks the latter.
_IR = """
module attributes {triton_xpu.target = "xpu:3", "ttg.num-ctas" = 1 : i32,
                   "ttg.num-warps" = 1 : i32, "ttg.threads-per-warp" = 64 : i32} {
  tt.func public @entry(%x: i32) {
    %v = tt.call @middle(%x) : (i32) -> i32
    tt.call @sink(%v) : (i32) -> ()
    tt.return
  }
  tt.func private @middle(%x: i32) -> i32 {
    %id = tt.get_program_id AXIS : i32
    %a:2 = tt.call @leaf(%x) : (i32) -> (i32, i32)
    %b:2 = tt.call @leaf(%id) : (i32) -> (i32, i32)
    %v = arith.subi %a#0, %b#1 : i32
    tt.return %v : i32
  }
  tt.func private @leaf(%x: i32) -> (i32, i32) {
    %id = tt.get_program_id AXIS : i32
    %n = tt.get_num_programs AXIS : i32
    %id2 = tt.get_program_id AXIS : i32
    %v = arith.addi %x, %id : i32
    %w = arith.subi %n, %id2 : i32
    tt.return %v, %w : i32, i32
  }
  tt.func private @sink(%x: i32) {
    tt.return
  }
}
"""


@pytest.mark.parametrize("axis", "xyz")
def test_private_grid_queries(tmp_path, axis):
    src = tmp_path / "grid.ttxir"
    src.write_text(_IR.replace("AXIS", axis))
    ctx = ir.context()
    ir.load_dialects(ctx)
    xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(src), ctx)
    mod.context = ctx
    assert mod.verify()
    pm = ir.pass_manager(ctx)
    xp = xpu.passes.ttxpuir
    xp.add_tritonxpu_loop_grid_pass(pm)
    pm.run(mod, "test-private-grid")
    assert mod.verify()
    path = tmp_path / "grid.mlir"
    mod.create_location_snapshot(str(path))
    grid = path.read_text()
    assert grid.count("scf.for ") == 1
    assert "tt.get_program_id" not in grid and "tt.get_num_programs" not in grid
    # Forward the logical grid dimension at the correct index, through the
    # middle function. Neither duplicate PID uses nor multiple calls add args.
    args = re.search(r"tt\.func public @entry\((.*)\) \{", grid)[1]
    dims = re.findall(r"(%\w+): i32", args)
    assert len(dims) == 4
    actual = re.search(r"tt\.call @middle\(([^)]+)\)", grid)[1].split(", ")
    assert len(actual) == 3 and actual[2] == dims[1 + "xyz".index(axis)]
    calls = re.findall(r"tt\.call @leaf\(([^)]+)\)", grid)
    assert len(calls) == 2 and all(len(c.split(", ")) == 3 for c in calls)
    assert re.search(r"tt\.call @sink\(%\w+\)", grid)

    pm = ir.pass_manager(ctx)
    passes.convert.add_scf_to_cf(pm)
    xp.add_allocate_xpu_shared_memory(pm)
    xp.add_convert_tritonxpu_to_llvm_pass(pm, 3, 128, False)
    pm.run(mod, "test-private-calls")
    assert mod.verify()
    path = tmp_path / "llvm.mlir"
    mod.create_location_snapshot(str(path))
    llvm = path.read_text()
    assert llvm.count("xpu.kernel") == 1 and llvm.count("llvm.func internal") == 3
    tail = "!llvm.ptr<2>, !llvm.ptr<1>, !llvm.ptr<1>"
    assert llvm.count(f"(i32, i32, i32, {tail}) ->") == 3
    assert f"(i32, {tail}) -> ()" in llvm
    assert re.findall(r"llvm\.extractvalue %\w+\[(\d+)\]", llvm) == ["0", "1", "0", "1"]
