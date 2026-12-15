"""Exercise the actual SDNN pass without a device or a precompiled test fixture."""
import pytest
from triton._C import libtriton as lib


@pytest.mark.skipif(not hasattr(lib, "xpu"), reason="XPU build required")
@pytest.mark.parametrize("dtype", ["f16", "bf16", "f32"])
@pytest.mark.parametrize("dma_core", [1, 6])
@pytest.mark.parametrize("event", [7, 66])
def test_sdnn_fill_orders_partial_dma(tmp_path, monkeypatch, dtype, dma_core, event):
    # The fill and DMA both write this tile. Different engines can execute
    # asynchronously even if the scheduler assigns the same issuing core.
    source = f"""
#tile = affine_map<(d0, d1) -> (d0 * 512 + d1)>
module {{
  func.func @load_tile(%in: memref<?x511x{dtype}, strided<[?, 1], offset: ?>, 1>, %rows: index) {{
    %zero = arith.constant 0.0 : f32
    %tile = memref.alloc() {{init_signal = 70 : i64}} : memref<16x512xf32, #tile>
    sdnn.ew fill %tile c %zero {{core_id = 1 : i32, signal = array<i32: {event}>, wait = array<i32: 70>}}
        : (memref<16x512xf32, #tile>, f32) -> ()
    %slice = memref.subview %tile[0, 0] [%rows, 511] [1, 1]
        : memref<16x512xf32, #tile> to memref<?x511xf32, strided<[512, 1]>>
    sdnn.dma in %in, %slice {{core_id = {dma_core} : i32, wait = array<i32: {event}>}}
        : memref<?x511x{dtype}, strided<[?, 1], offset: ?>, 1> memref<?x511xf32, strided<[512, 1]>> ->
    return
  }}
}}
"""
    path = tmp_path / "partial.mlir"
    path.write_text(source)
    ctx = lib.ir.context()
    lib.ir.load_dialects(ctx)
    lib.xpu.load_dialects(ctx)
    # Load the same dependent dialects as the SDNN pipeline.
    empty = tmp_path / "empty.mlir"
    empty.write_text("module {}")
    seed = lib.ir.parse_mlir_module(str(empty), ctx)
    setup = lib.ir.pass_manager(ctx)
    lib.xpu.passes.ttsdnnir.add_sdnn_row_contracts_pass(setup)
    setup.run(seed, "test")
    mod = lib.ir.parse_mlir_module(str(path), ctx)
    pm = lib.ir.pass_manager(ctx)
    lib.xpu.passes.ttsdnnir.add_sdnn_event_order_pass(pm)
    pm.run(mod, "test")
    # Some XPU builds suppress str(mod). Capture the next pass input.
    monkeypatch.setenv("TRITON_REPRODUCER_PATH", str(tmp_path / "post"))
    lib.ir.pass_manager(ctx).run(mod, "inspect")
    lines = (tmp_path / "post.inspect.repro.mlir").read_text().splitlines()
    fill, = (line for line in lines if "sdnn.ew" in line)
    copy, = (line for line in lines if "sdnn.dma" in line)
    assert f"signal = array<i32: {event}>" in fill
    assert f"wait = array<i32: {event}>" in copy
