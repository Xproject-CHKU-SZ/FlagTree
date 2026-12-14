"""MLU fullgraph regression for the zero-copy PT2 execution view."""
import unittest
import torch
from model_import_adapters.pt2_compile_compat import pt2_execution_module


@unittest.skipUnless(hasattr(torch, "mlu") and torch.mlu.is_available(), "Requires real MLU")
class Pt2ExecutionModuleTests(unittest.TestCase):
    def test_forward_state_and_input_guards_are_retained(self):
        class Model(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.proj = torch.nn.Linear(16, 8)

            def forward(self, value):
                return self.proj(value).sigmoid() + 1

        source = Model().to("mlu").eval()
        inputs = (torch.randn(2, 16, device="mlu"),)
        with torch.no_grad():
            program = torch.export.export(source, inputs, strict=False).run_decompositions()
        original = program.module()
        code = original.code
        state = original.state_dict(keep_vars=True)
        executable, evidence = pt2_execution_module(original)
        self.assertEqual(executable._forward_pre_hooks, original._forward_pre_hooks)
        self.assertTrue(executable._forward_pre_hooks)
        self.assertEqual(executable.forward.__code__.co_code, original.forward.__code__.co_code)
        self.assertEqual(list(executable.state_dict()), list(state))
        for name, tensor in executable.state_dict(keep_vars=True).items():
            self.assertIs(tensor, state[name])
        with torch.no_grad():
            reference = original(*inputs)
            torch.testing.assert_close(executable(*inputs), reference, atol=0, rtol=0)
            actual = torch.compile(executable, fullgraph=True)(*inputs)
        torch.mlu.synchronize()
        torch.testing.assert_close(actual, reference, atol=3e-4, rtol=3e-4)
        with self.assertRaisesRegex(RuntimeError, "shape.*equal to 2"):
            with torch.no_grad():
                executable(torch.randn(3, 16, device="mlu"))
        self.assertEqual(original.code, code)
        self.assertFalse(evidence["graph_operations_modified"])

    def test_regular_module_is_rejected(self):
        with self.assertRaises(TypeError):
            pt2_execution_module(torch.nn.Linear(2, 2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
