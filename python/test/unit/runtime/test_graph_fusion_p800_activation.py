"""CPU safety contracts for the legacy P800 native activation pass.

Numerical hardware acceptance is separate: these checks ensure that an
unsupported compiler or unrelated expression cannot acquire a placeholder.
"""
from contextvars import Context
import importlib.util
from pathlib import Path
import unittest
from unittest import mock

_SOURCE = (Path(__file__).resolve().parents[3] / "triton" / "experimental" / "graph_fusion" /
           "_p800_native_activation.py")
_SPEC = importlib.util.spec_from_file_location("_p800_activation_contracts", _SOURCE)
activation = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(activation)


def _unsupported_pipeline(mod, metadata, opt):
    return mod


def _missing_table_pipeline(mod, metadata, opt):
    xpu.passes.ttsdnnir.add_tritonsdnn_fuse_relu_activation_pass(pm)  # noqa: F821
    return mod


class NativeActivationSafetyTests(unittest.TestCase):

    def test_scope_is_context_local_and_restored_after_failure(self):
        with self.assertRaisesRegex(LookupError, "compile failed"):
            with activation.activation_scope():
                self.assertTrue(activation._ENABLED.get())
                self.assertFalse(Context().run(activation._ENABLED.get))
                with self.assertRaisesRegex(RuntimeError, "nested"):
                    with activation.activation_scope():
                        pass
                raise LookupError("compile failed")
        self.assertFalse(activation._ENABLED.get())

    def test_inactive_pass_does_not_touch_native_module(self):
        module, metadata = object(), {}
        with mock.patch.object(activation, "serialize") as serialize:
            self.assertIs(activation.prepare(module, metadata), module)
        serialize.assert_not_called()
        self.assertEqual(metadata, {"native_exact_gelu": "[]", "native_relu": "[]"})

    def test_unknown_or_incomplete_native_pipeline_is_rejected(self):
        for pipeline in (_unsupported_pipeline, _missing_table_pipeline):
            with self.subTest(pipeline=pipeline.__name__):
                with self.assertRaisesRegex(RuntimeError, "unknown native SDNN"):
                    activation.install_stage(pipeline)

    def test_table_boundary_uses_passes_and_preserves_range_choice(self):
        source = """def make_ttxir(mod, metadata, opt):
    pm = mod
    window = opt.exp_range
    xpu.passes.ttsdnnir.add_tritonsdnn_fuse_relu_activation_pass(pm, opt.arch)
    if window != ':0':
        value = parse_floating_range_string(window)
        xpu.passes.ttsdnnir.add_tritonsdnn_ew_act_table_pass(pm, value)
    else:
        xpu.passes.ttsdnnir.add_tritonsdnn_ew_act_table_pass(pm, None)
    return mod
"""
        table = 'xpu.passes.ttsdnnir.add_tritonsdnn_ew_act_table_pass'
        for text in (source, source.replace('window', 'opt.exp_range').replace('    opt.exp_range = opt.exp_range\n', '')):
            with self.subTest(source=text), mock.patch('inspect.getsource', return_value=text):
                activation.install_stage.cache_clear()
                run = activation.install_stage(_unsupported_pipeline)
                manager, api = object(), mock.Mock()
                run.__globals__.update(xpu=api, parse_floating_range_string=lambda s: s)
                for value in (':0', '-10:5'):
                    api.reset_mock()
                    run(manager, {}, mock.Mock(exp_range=value, arch=3))
                    self.assertEqual(api.passes.ttsdnnir.method_calls, [
                        mock.call.add_tritonsdnn_fuse_relu_activation_pass(manager, 3),
                        mock.call.add_tritonsdnn_ew_act_table_pass(manager, None if value == ':0' else value),
                    ])
        for text in (source.replace(table + '(pm, None)', 'pass'),
                     source.replace(table + '(pm, value)', table + '(pm, value)\n        ' + table + '(pm, value)'),
                     source.replace('if window', 'another_pass(pm)\n    if window')):
            with self.subTest(source=text), mock.patch('inspect.getsource', return_value=text):
                activation.install_stage.cache_clear()
                with self.assertRaisesRegex(RuntimeError, 'unknown native SDNN'):
                    activation.install_stage(_unsupported_pipeline)

    def test_real_exp_cannot_be_reinterpreted_as_gelu_placeholder(self):
        module = object()
        text = "%actual = math.exp %x : tensor<32x32xf32>"
        with mock.patch.object(activation, "serialize", return_value=text), \
             mock.patch.object(activation, "parse") as parse:
            result, rewrites = activation.exact_gelu_to_placeholder(module, ".")
        self.assertIs(result, module)
        self.assertEqual(rewrites, [])
        parse.assert_not_called()

    def test_full_k_relu_defines_its_own_unit_and_requires_zero(self):
        text = """%z = arith.constant 0.000000e+00 : f32
  sdnn.ew maximum %d src0 %s c %z {axis = 1 : i32} : (memref<8xf32>, memref<8xf32>, f32) -> ()
"""
        with mock.patch.object(activation, "serialize", return_value=text) as serialize, \
             mock.patch.object(activation, "parse") as parse:
            _, records = activation.restore_relu(object(), ".")
            self.assertEqual(len(records), 1)
            body = parse.call_args.args[1]
            self.assertLess(body.index("arith.constant 1.000000e+00 : f32"), body.index("sdnn.ew linear"))
            self.assertIn("a %f06_relu_unit_0 {activation = 1 : i32, axis = 1 : i32}", body)
            serialize.return_value = text.replace("0.000000e+00", "2.000000e+00")
            with self.assertRaisesRegex(AssertionError, "ReLU"):
                activation.restore_relu(object(), ".")
            parse.assert_called_once()

    def test_unrelated_comparison_does_not_become_relu(self):
        module = object()
        text = """%cst = arith.constant dense<1.000000e+00> : tensor<32x32xf32>
%cmp = arith.cmpf ogt, %cst, %x : tensor<32x32xf32>
%out = arith.select %cmp, %cst, %x : tensor<32x32xi1>, tensor<32x32xf32>
"""
        with mock.patch.object(activation, "serialize", return_value=text), \
             mock.patch.object(activation, "parse") as parse:
            result, rewrites = activation.relu(module, ".", "native_relu_placeholder")
        self.assertIs(result, module)
        self.assertEqual(rewrites, [])
        parse.assert_not_called()


if __name__ == "__main__":
    unittest.main()
