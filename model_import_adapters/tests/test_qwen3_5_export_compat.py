"""MLU-only regressions for canonical Qwen3.5 export and state restoration."""
import unittest
from types import SimpleNamespace
import tempfile
import os

import torch

from model_import_adapters.qwen3_5_export_compat import (
    CoreSiLU, canonical_qwen_export, core_softplus,
)


class _Softplus(torch.nn.Module):
    def forward(self, value):
        return core_softplus(value)


@unittest.skipUnless(hasattr(torch, "mlu") and torch.mlu.is_available(), "Requires real MLU")
class QwenExportCompatibilityTests(unittest.TestCase):
    def test_canonical_activations_survive_core_decomposition(self):
        for dtype in (torch.bfloat16, torch.float32):
            inputs = (torch.linspace(-30, 30, 8192, device="mlu", dtype=dtype),)
            for module in (CoreSiLU().eval(), _Softplus().eval()):
                with self.subTest(dtype=dtype, module=type(module).__name__), torch.no_grad():
                    reference = module(*inputs)
                    core = torch.export.export(module, inputs, strict=False).run_decompositions()
                    actual = core.module()(*inputs)
                    torch.testing.assert_close(actual, reference, atol=0, rtol=0)
                    self.assertTrue(bool(torch.isfinite(actual).all()))
                    self.assertEqual(actual.dtype, dtype)

    def test_model_and_global_state_restore_on_success_and_exception(self):
        import transformers.models.qwen3_5.modeling_qwen3_5 as qwen

        model = qwen.Qwen3_5MLP(SimpleNamespace(hidden_size=16, hidden_act="silu"), 32)
        model = model.to(device="mlu", dtype=torch.bfloat16).eval()
        activation = model.act_fn
        original_map, original_flag = qwen.ACT2FN, qwen.is_torchdynamo_exporting
        identity = [(p.data_ptr(), p.dtype) for p in model.parameters()]
        probe = torch.randn(2, 4, 16, device="mlu", dtype=torch.bfloat16)
        with torch.no_grad():
            baseline = model(probe)
        for fail in (False, True):
            try:
                with canonical_qwen_export(model):
                    self.assertIsInstance(model.act_fn, CoreSiLU)
                    self.assertTrue(qwen.is_torchdynamo_exporting())
                    if fail:
                        raise ValueError("intentional rollback probe")
            except ValueError as exc:
                self.assertEqual(str(exc), "intentional rollback probe")
            self.assertIs(model.act_fn, activation)
            self.assertIs(qwen.ACT2FN, original_map)
            self.assertIs(qwen.is_torchdynamo_exporting, original_flag)
            self.assertEqual([(p.data_ptr(), p.dtype) for p in model.parameters()], identity)
            with torch.no_grad():
                torch.testing.assert_close(model(probe), baseline, atol=0, rtol=0)

    def test_unused_export_symbol_survives_input_contract_roundtrip(self):
        from sympy import Symbol
        from torch.utils._sympy.value_ranges import ValueRanges
        from model_import_adapters.shape_constraints import build_input_shape_constraints

        class AddOne(torch.nn.Module):
            def forward(self, value):
                return value + 1

        inputs = (torch.ones(2, 27, device="mlu"),)
        program = torch.export.export(AddOne(), inputs, strict=False)
        # Reproduce serde dropping a range whose symbol has no graph use.
        program.range_constraints[Symbol("s99")] = ValueRanges(2, 64)
        schema = {"positional": ["arg_0"], "keyword": []}
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as temporary:
            path = os.path.join(temporary, "orphan.pt2")
            torch.export.save(program, path)
            restored = torch.export.load(path)
        self.assertTrue(program.range_constraints)
        self.assertFalse(restored.range_constraints)
        self.assertEqual(build_input_shape_constraints(program, schema),
                         build_input_shape_constraints(restored, schema))
        # The raw graph ranges remain available for provenance.
        self.assertEqual(str(next(iter(program.range_constraints))), "s99")

    def test_dynamic_input_bounds_survive_real_pt2_roundtrip(self):
        from model_import_adapters.shape_constraints import build_input_shape_constraints

        class AddOne(torch.nn.Module):
            def forward(self, value):
                return value + 1

        inputs = (torch.ones(3, 27, device="mlu"),)
        domain = torch.export.Dim("batch", min=2, max=8)
        program = torch.export.export(AddOne(), inputs, dynamic_shapes=({0: domain},), strict=False)
        schema = {"positional": ["arg_0"], "keyword": []}
        before = build_input_shape_constraints(program, schema)
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as temporary:
            path = os.path.join(temporary, "dynamic.pt2")
            torch.export.save(program, path)
            restored = torch.export.load(path)
        self.assertEqual(before, build_input_shape_constraints(restored, schema))
        self.assertEqual(before["inputs"][0]["axes"][0]["bounds"]["upper"], "8")
        with torch.no_grad():
            torch.testing.assert_close(restored.module()(*inputs), inputs[0] + 1)

    def test_gated_forward_instance_binding_restores(self):
        import transformers.models.qwen3_5.modeling_qwen3_5 as qwen

        config = qwen.Qwen3_5TextConfig(
            hidden_size=16, linear_num_key_heads=2, linear_num_value_heads=2,
            linear_key_head_dim=8, linear_value_head_dim=8, linear_conv_kernel_dim=4,
        )
        model = qwen.Qwen3_5GatedDeltaNet(config, 0).to("mlu")
        original = model.forward
        had_instance = "forward" in model.__dict__
        with canonical_qwen_export(model):
            self.assertIn("forward", model.__dict__)
            self.assertIsNot(model.forward.__func__, original.__func__)
        self.assertEqual("forward" in model.__dict__, had_instance)
        self.assertEqual(model.forward, original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
