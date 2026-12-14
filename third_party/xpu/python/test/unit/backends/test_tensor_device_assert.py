"""Keep tensor assertions while computing their exact all-lanes predicate."""
import pytest


@pytest.mark.parametrize("shape", ["4", "2x3", "2x2x2", ""])
def test_static_tensor_predicate_becomes_scalar_without_erasing_assert(tmp_path, shape):
    from triton._C.libtriton import ir, xpu
    context = ir.context()
    ir.load_dialects(context)
    xpu.load_dialects(context)
    tensor = f"tensor<{shape+'x' if shape else ''}i1>"
    file = tmp_path / "tensor-assert.ttir"
    file.write_text(f'''module {{
      tt.func @probe() {{
        %condition = arith.constant dense<true> : {tensor}
        tt.assert %condition, "all lanes, including the last" : {tensor}
        tt.return
      }}
    }}''')
    module = ir.parse_mlir_module(str(file), context)
    module.context = context
    assert xpu.llvm.scalarize_device_tensor_asserts(module) == 1
    assert module.verify()
    assert xpu.llvm.scalarize_device_tensor_asserts(module) == 0
    text = module.str()
    if text:  # Conceal builds intentionally do not expose module text.
        assert text.count("tt.assert") == 1
        assert "tensor.extract" not in text
        assert "tt.reduce" not in text


def test_scalar_predicate_is_unchanged(tmp_path):
    from triton._C.libtriton import ir, xpu
    context = ir.context()
    ir.load_dialects(context)
    file = tmp_path / "scalar.ttir"
    file.write_text('module { tt.func @probe(%c: i1) { tt.assert %c, "same" : i1 tt.return } }')
    module = ir.parse_mlir_module(str(file), context)
    module.context = context
    assert xpu.llvm.scalarize_device_tensor_asserts(module) == 0
    assert module.verify()


def test_opaque_tensor_argument_fails_closed_without_changing_assert(tmp_path):
    from triton._C.libtriton import ir, xpu
    context = ir.context()
    ir.load_dialects(context)
    file = tmp_path / "opaque.ttir"
    file.write_text('module { tt.func @probe(%c: tensor<4xi1>) { tt.assert %c, "opaque" : tensor<4xi1> tt.return } }')
    module = ir.parse_mlir_module(str(file), context)
    module.context = context
    assert xpu.llvm.scalarize_device_tensor_asserts(module) == -1
    assert module.verify()
    text = module.str()
    if text:
        assert text.count("tt.assert") == 1
        assert "scf.for" not in text


@pytest.mark.parametrize("write_between", [False, True])
def test_global_load_lane_replay_and_intervening_write_guard(tmp_path, write_between):
    from triton._C.libtriton import ir, xpu
    context = ir.context()
    ir.load_dialects(context)
    xpu.load_dialects(context)
    file = tmp_path / "load.ttir"
    store = "tt.store %p, %v : tensor<4x!tt.ptr<f32>>" if write_between else ""
    file.write_text('''module { tt.func @probe(%base: !tt.ptr<f32>) {
      %i = tt.make_range {start = 0 : i32, end = 4 : i32} : tensor<4xi32>
      %b = tt.splat %base : !tt.ptr<f32> -> tensor<4x!tt.ptr<f32>>
      %p = tt.addptr %b, %i : tensor<4x!tt.ptr<f32>>, tensor<4xi32>
      %v = tt.load %p : tensor<4x!tt.ptr<f32>>
      %z = arith.constant dense<0.0> : tensor<4xf32>
      %c = arith.cmpf ogt, %v, %z : tensor<4xf32>
      ''' + store + '''
      tt.assert %c, "all loads" : tensor<4xi1>
      tt.return
    } }''')
    module = ir.parse_mlir_module(str(file), context)
    module.context = context
    assert xpu.llvm.scalarize_device_tensor_asserts(module) == (-1 if write_between else 1)
    assert module.verify()
    text = module.str()
    if text and not write_between:
        assert "scf.for" in text
        assert "tensor.extract" not in text
        assert text.count("tt.assert") == 1
