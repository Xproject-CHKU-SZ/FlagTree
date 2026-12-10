"""Replay only UnrollControl on a saved valid TTXIR module. No GPU needed."""
from pathlib import Path
import importlib.util
import sys

library, input_file, output_file = sys.argv[1:4]
spec = importlib.util.spec_from_file_location("libtriton", library)
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
ctx = native.ir.context()
native.ir.load_dialects(ctx)
native.xpu.load_dialects(ctx)
mod = native.ir.parse_mlir_module(input_file, ctx)
pm = native.ir.pass_manager(ctx)
native.xpu.passes.ttxpuir.add_tritonxpu_unroll_control_pass(pm, 128, 64, False, 2, 24, True, 0, False)
try:
    pm.run(mod, "ordinary_axis0_isolated")
    outcome = "passed"
except RuntimeError as exc:
    outcome = str(exc)
mod.create_location_snapshot(output_file)
print(outcome)
sys.exit(0 if outcome == "passed" else 1)
