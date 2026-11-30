"""OffsetAnalysis must distinguish a predicate DMA from a strided bulk copy."""
import pytest

lib = pytest.importorskip("triton._C.libtriton")
pytestmark = pytest.mark.skipif(not hasattr(lib, "xpu"), reason="XPU build required")


@pytest.mark.parametrize("predicated, expected_stride", [(True, 1), (False, 12)])
def test_local_stride_after_offset_analysis(tmp_path, predicated, expected_stride):
    # Pin the source stride so the test isolates propagation to the LM users.
    gm = "tensor<16x!tt.ptr<f32>, #cluster>"
    lm = "tensor<16x!tt.ptr<f32, 0>, #cluster>"
    fp32 = "tensor<16xf32, #cluster>"
    mask = "tensor<16xi1, #cluster>"
    operands = "%src, %mask" if predicated else "%src"
    types = f"{gm}, {mask}" if predicated else gm
    source = f"""
#cluster = #triton_xpu.cluster<{{sizePerCore = [16], coresPerGroup = [1], groupsPerCluster = [1], order = [0]}}>
module {{
  tt.func @copy(%base: !tt.ptr<f32>, %mask: {mask}) {{
    %src = tt.splat %base : !tt.ptr<f32> -> {gm}
    %ptr = "triton_xpu.gm2lm"({operands}) <{{
      SVOpt = false, atomicSim = false, cache = false, fixedStride = 12 : si32,
      handwrittenOffsetState = true, lrie = -1 : si32, offsetState = -1 : si32,
      operandSegmentSizes = array<i32: 1, {int(predicated)}, 0, 0>,
      rowLen = -1 : si64, rowStride = -1 : si64, syncMode = 1 : i32, tensorColSize = -1 : si32
    }}> : ({types}) -> {lm}
    %v = "triton_xpu.load"(%ptr) <{{
      SVOpt = false, bf16Tofp32Unordered = false, isDiscrete = false,
      operandSegmentSizes = array<i32: 1, 0, 0, 0>, stride = 1 : si32,
      syncMode = 1 : i32, tensorColSize = -1 : si32
    }}> : ({lm}) -> {fp32}
    tt.return
  }}
}}
"""
    path = tmp_path / "dma.mlir"
    path.write_text(source)
    ctx = lib.ir.context()
    lib.ir.load_dialects(ctx)
    lib.xpu.load_dialects(ctx)
    mod = lib.ir.parse_mlir_module(str(path), ctx)
    pm = lib.ir.pass_manager(ctx)
    lib.xpu.passes.ttxpuir.add_tritonxpu_offset_state_pass(pm, False, 512, False)
    pm.run(mod, "test")
    ir = str(mod).splitlines()
    transfer, = (line for line in ir if '"triton_xpu.gm2lm"' in line)
    load, = (line for line in ir if '"triton_xpu.load"' in line)
    assert f"fixedStride = {expected_stride} : si32" in transfer
    assert f"stride = {expected_stride} : si32" in load
