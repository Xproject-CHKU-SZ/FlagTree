import operator
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import torch
from torch import fx

from triton.experimental.graph_fusion import _engine_runtime as engine


class EngineAdmissionTests(unittest.TestCase):
    def test_opaque_wrapper_does_not_deduplicate_different_orders(self):
        from triton.experimental.graph_fusion._plan_identity import executable_key, identity

        signature = [identity("def call(args):\n    return helper(args)")]
        self.assertNotEqual(executable_key(signature, ("matrix-first",)),
                            executable_key(signature, ("cluster-first",)))

    def attention(self, dropout, output_index):
        graph = fx.Graph()
        x = graph.placeholder("x")
        out = graph.call_function(torch.ops.aten._scaled_dot_product_efficient_attention.default,
                                  (x, x, x, None, False), {"dropout_p": dropout})
        graph.output(graph.call_function(operator.getitem, (out, output_index)))
        return fx.GraphModule({}, graph)

    def test_no_replay_of_dropout_or_rng_outputs(self):
        self.assertIsNone(engine.replay_barrier(self.attention(0.0, 0)))
        self.assertIsNotNone(engine.replay_barrier(self.attention(0.25, 0)))
        self.assertIsNotNone(engine.replay_barrier(self.attention(0.0, 2)))

    def test_projection_can_be_replayed_without_marking_its_wrapper_fresh(self):
        from triton.experimental.graph_fusion import _p800_projection_residual

        graph = fx.Graph()
        x = graph.placeholder("x")
        product = graph.call_function(_p800_projection_residual._product._opoverload, (x, x, x))
        graph.output(product)
        self.assertEqual(engine.replay_barriers(fx.GraphModule({}, graph)), [])
        self.assertNotIn("projection_residual", engine._PURE_P800)

    def test_reports_all_distinct_blockers(self):
        graph = fx.Graph()
        x = graph.placeholder("x")
        first = graph.call_function(torch.ops.aten.rand_like.default, (x,))
        next_value = graph.call_function(torch.ops.aten.rand_like.default, (first,))
        result = graph.call_function(torch.ops.aten.add_.Tensor, (x, next_value))
        graph.output(result)
        self.assertEqual(engine.replay_barriers(fx.GraphModule({}, graph)), ["aten.rand_like.default", "aten.add_.Tensor"])

    def test_registered_native_wrappers_inherit_their_underlying_effects(self):
        from triton.experimental.graph_fusion._operator_precision import _native_schema

        graph = fx.Graph()
        x = graph.placeholder("x")
        lookup = _native_schema(torch.ops.aten.embedding.default)
        random_values = _native_schema(torch.ops.aten.rand_like.default)
        result = graph.call_function(lookup, (x, x))
        graph.output(graph.call_function(random_values, (result,)))
        self.assertEqual(engine.replay_barriers(fx.GraphModule({}, graph)), [str(random_values)])

    def test_native_physical_schedule_keeps_fx_algorithm(self):
        graph = fx.Graph()
        x = graph.placeholder("x")
        gelu = graph.call_function(torch.ops.aten.gelu.default, (x,))
        norm = graph.call_function(torch.ops.aten.layer_norm.default, (gelu, [8]))
        graph.output(norm)
        original = fx.GraphModule({}, graph)
        self.assertIsNone(engine.replay_barrier(original))
        audit = {}
        compiled = SimpleNamespace(current_callable=lambda args: None, mutated_input_idxs=[], output_strides=[])
        def compiler(gm):
            self.assertEqual(gm.code, original.code)
            return compiled
        with patch.dict("os.environ", {"FLAGTREE_P800_ENGINE_SCHEDULE": "single"}), \
                patch.object(engine, "install_codegen"):
            result = engine.compile_plans(original, (), {}, compiler, audit, fuse_graph=False)
        self.assertIs(result, compiled)
        receipt, = audit["graph_fusion"]
        self.assertTrue(receipt["physical_only"])
        self.assertEqual(receipt["selected"], "fused/single")


if __name__ == "__main__":
    unittest.main()
