"""SDNN cf.assert shares the actual XPU device ABI, without host libc calls."""
import pytest


def module_from_text(tmp_path, text):
    triton = pytest.importorskip("triton")
    from triton._C.libtriton import ir
    context = ir.context()
    ir.load_dialects(context)
    file = tmp_path / "assert.mlir"
    file.write_text(text)
    module = ir.parse_mlir_module(str(file), context)
    module.context = context
    return triton, module


def test_cf_assert_uses_fixed_four_argument_device_abi(tmp_path):
    triton, module = module_from_text(tmp_path, '''module {
      llvm.func @probe(%condition: i1) {
        cf.assert %condition, "device probe"
        llvm.return
      }
    }''')
    from triton._C.libtriton import llvm, xpu
    assert xpu.llvm.lower_device_cf_asserts(module, 3, 8192, False) == 1
    assert module.verify()
    assert module.has_function("__assert_fail")
    assert not module.has_function("puts")
    assert not module.has_function("abort")
    assert xpu.llvm.lower_device_cf_asserts(module, 3, 8192, False) == 0
    llvm.init_targets()
    llvm_context = llvm.context()
    llvm_module = llvm.to_module(module, llvm_context)
    lowered = llvm_module._ir_for_lowering()
    declaration = next(line for line in lowered.splitlines() if "declare" in line and "@__assert_fail" in line)
    assert "..." not in declaration
    assert declaration.count("ptr") == 3 and "i32" in declaration
    assert "unreachable" in lowered


def test_cf_assert_outside_lowered_function_is_rejected(tmp_path):
    _, module = module_from_text(tmp_path, '''module {
      tt.func @probe(%condition: i1) {
        cf.assert %condition, "must not disappear"
        tt.return
      }
    }''')
    from triton._C.libtriton import xpu
    assert xpu.llvm.lower_device_cf_asserts(module, 3, 8192, False) == -1
    assert module.verify()
