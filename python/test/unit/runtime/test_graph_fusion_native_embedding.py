"""M04 keeps functional embedding's argument validation and max_norm mutation."""
import unittest
from unittest.mock import patch

import torch
import torch.nn.functional as F
from torch import fx
from torch.fx.experimental.proxy_tensor import make_fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _p800_native_embedding as compat


class NativeEmbeddingTests(unittest.TestCase):
    def test_matching_and_lowering_scope(self):
        from torch._inductor import lowering

        self.assertEqual(compat.embedding_compile_options(fx.symbolic_trace(lambda x: x.relu())), {})
        aten = torch.ops.aten.embedding.default
        old = lowering.lowerings[aten]
        mode = FakeTensorMode()
        device = torch.device('cuda', 0)
        graph = fx.Graph()
        weight, ids = graph.placeholder('weight'), graph.placeholder('ids')
        lookups = [graph.call_function(aten, (weight, ids)) for _ in range(2)]
        lookups[0].meta['val'] = FakeTensor(mode, torch.empty(4, 2, device='meta'), device)
        lookups[1].meta['val'] = torch.empty(4, 2)
        graph.output(tuple(lookups))
        gm = fx.GraphModule(torch.nn.Module(), graph)
        inner = compat.embedding_compile_options(gm)['inner_compile']
        with patch('torch._inductor.compile_fx.compile_fx_inner', return_value=7) as stock, \
                patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True):
            self.assertEqual(inner(gm, [], is_inference=True), 7)
        stock.assert_called_once_with(gm, [], is_inference=True)
        self.assertIsNot(lookups[0].target, aten)
        self.assertIs(lookups[1].target, aten)
        self.assertIs(lowering.lowerings[aten], old)
        with patch('torch._inductor.ir.FallbackKernel.create', return_value=None) as create:
            lowering.lowerings[lookups[0].target](weight, ids)
        create.assert_called_once_with(aten, weight, ids)

    def test_lookup_values_mutation_and_bounds(self):
        ids = torch.tensor([[0, 2, 3], [3, 2, 1]], dtype=torch.int32).T
        weights = torch.arange(16, dtype=torch.float32).reshape(4, 4)
        device = torch.device('cuda', 0)
        mode = FakeTensorMode()
        for padding_idx, max_norm, norm_type, scale_grad, sparse in (
            (None, None, 2., False, False), (-1, 1., 1., True, False), (2, None, 2., False, True),
        ):
            def functional(w, i):
                return F.embedding(i, w, padding_idx, max_norm, norm_type, scale_grad, sparse)

            self.assertIn('inner_compile', compat.embedding_compile_options(fx.symbolic_trace(functional)))
            expected_weight = weights.clone()
            expected_output = functional(expected_weight, ids)
            gm = make_fx(functional)(weights.clone(), ids)
            lookups = [n for n in gm.graph.nodes if n.target is torch.ops.aten.embedding.default]
            self.assertEqual(len(lookups), 1)
            n = lookups[0]
            n.meta['val'] = FakeTensor(mode, torch.empty(expected_output.shape, device='meta'), device)
            with patch('torch._inductor.compile_fx.compile_fx_inner', side_effect=lambda g, ex: g.forward), \
                    patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True):
                lowered = compat.embedding_compile_options(gm)['inner_compile'](gm, [])
            actual_weight = weights.clone()
            torch.testing.assert_close(lowered(actual_weight, ids), expected_output, rtol=0, atol=0)
            torch.testing.assert_close(actual_weight, expected_weight, rtol=0, atol=0)
            if max_norm is None:
                for bad_index in (-1, weights.size(0)):
                    with self.assertRaises((IndexError, RuntimeError)):
                        lowered(weights, torch.tensor([bad_index]))

    def test_advanced_index_reads_preserve_values_and_bounds(self):
        from torch._inductor import lowering
        aten = torch.ops.aten.index.Tensor
        original_lowering = lowering.lowerings[aten]
        mode = FakeTensorMode()
        device = torch.device('cuda', 0)
        for dtype in (torch.float16, torch.float32):
            x = torch.arange(3 * 7 * 8, dtype=dtype).reshape(3, 7, 8).transpose(1, 2)
            cases = (
                (lambda a, i, j: a[i, j], torch.tensor([0, 2]), torch.tensor([-1, 1])),
                (lambda a, i, j: a[i[:, None], j[None, :]], torch.tensor([0, -1]), torch.tensor([0, 2, -1])),
                (lambda a, i, j: a[:, i, j], torch.tensor([1, -1]), torch.tensor([0, -1])),
            )
            for fn, i, j in cases:
                expected = fn(x, i, j)
                self.assertIn('inner_compile', compat.embedding_compile_options(fx.symbolic_trace(fn)))
                gm = make_fx(fn)(x, i, j)
                reads = [n for n in gm.graph.nodes if n.target is aten]
                self.assertEqual(len(reads), 1)
                reads[0].meta['val'] = FakeTensor(mode, torch.empty(expected.shape, device='meta', dtype=dtype), device)
                with patch('torch._inductor.compile_fx.compile_fx_inner', side_effect=lambda g, ex: g.forward), \
                        patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True):
                    lowered = compat.embedding_compile_options(gm)['inner_compile'](gm, [])
                self.assertIsNot(reads[0].target, aten)
                torch.testing.assert_close(lowered(x, i, j), expected, rtol=0, atol=0)
                self.assertEqual(lowered(x, i, j).dtype, dtype)
                with self.assertRaises((IndexError, RuntimeError)):
                    lowered(x, i, torch.full_like(j, 99))
        self.assertIs(lowering.lowerings[aten], original_lowering)

    def test_basic_slice_remains_a_view(self):
        x = torch.arange(24, dtype=torch.float32).reshape(3, 8)
        fn = lambda a: a[:, 1:]
        gm = make_fx(fn)(x)
        original = [(n.op, n.target) for n in gm.graph.nodes]
        with patch('torch._inductor.compile_fx.compile_fx_inner', side_effect=lambda g, ex: g.forward):
            lowered = compat._compile_embeddings(gm, [])
        result = lowered(x)
        self.assertEqual([(n.op, n.target) for n in gm.graph.nodes], original)
        self.assertEqual(result.untyped_storage().data_ptr(), x.untyped_storage().data_ptr())
        self.assertEqual(result.storage_offset(), 1)


if __name__ == '__main__':
    unittest.main()
