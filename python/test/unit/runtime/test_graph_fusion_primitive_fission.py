"""Exercise executable operator fission, view contracts and shared FX results."""
import unittest

import torch
from triton.experimental.graph_fusion import primitive_fission
from triton.experimental.graph_fusion._primitive_fission import decompose


class PrimitiveFissionTests(unittest.TestCase):
    def expand(self, op, *args, **kwargs):
        self.ops = []

        def emit(primitive, *inputs, **options):
            self.ops.append(primitive)
            return primitive(*inputs, **options)

        return decompose(op, args, kwargs, emit)

    def test_softmax_axes_dtypes_and_layout(self):
        x = torch.tensor([[-13., 2., 7.], [1000., 999., 998.]]).t()
        for op in (torch.ops.aten.softmax.int, torch.ops.aten.log_softmax.int):
            for dtype in (torch.float32, torch.float64, torch.bfloat16, torch.float16):
                with self.subTest(op=op, dtype=dtype):
                    args = (x, 0, dtype)
                    result = self.expand(op, *args)
                    torch.testing.assert_close(result, op(*args), check_stride=True)
                    self.assertEqual(self.ops.count(torch.ops.aten.exp.default), 1)
                    self.assertIn(torch.ops.aten.expand.default, self.ops)

    def test_softmax_nonfinite_and_empty(self):
        x = torch.tensor([[0., float('-inf')], [float('-inf')]*2, [float('inf'), 1.]])
        op = torch.ops.aten._softmax.default
        torch.testing.assert_close(self.expand(op, x, -1, False), op(x, -1, False), equal_nan=True)
        self.assertIs(self.expand(op, x[:, :0], 1, False), NotImplemented)
        self.assertIs(self.expand(op, x, 7, False), NotImplemented)

    def test_layer_norm_optional_parameters_and_returned_moments(self):
        x = (torch.arange(48, dtype=torch.float64)/10).reshape(2, 4, 6).transpose(1, 2)
        size = list(x.shape[-2:])
        for op in (torch.ops.aten.layer_norm.default, torch.ops.aten.native_layer_norm.default):
            for w,b in ((None, None), (torch.full(size, 0.5, dtype=x.dtype), torch.ones(size, dtype=x.dtype))):
                args = (x, size, w, b, 1e-4)
                torch.testing.assert_close(self.expand(op, *args), op(*args), check_stride=True)
                self.assertIn(torch.ops.aten.var_mean.correction, self.ops)
        self.assertIs(self.expand(op, x, [2]), NotImplemented)
        self.assertIs(self.expand(torch.ops.aten.layer_norm.default, x.half(), size), NotImplemented)

    def test_gelu_modes_and_noncontiguous_layout(self):
        x = torch.linspace(-6., 6., 40).reshape(4, 10).t()
        op = torch.ops.aten.gelu.default
        for mode in ('none','tanh'):
            torch.testing.assert_close(self.expand(op, x, approximate=mode), op(x, approximate=mode), check_stride=True)
        self.assertIs(self.expand(op, x, approximate='invalid'), NotImplemented)

    def test_split_preserves_output_order_aliases_and_offsets(self):
        x = torch.arange(36.).reshape(6, 6)[1:, ::2]
        for op, parts, dim in ((torch.ops.aten.chunk.default, 4, 0),
                               (torch.ops.aten.split.Tensor, 2, 0),
                               (torch.ops.aten.split_with_sizes.default, [1, 0, 2], -1)):
            args = (x, parts, dim)
            actual = self.expand(op, *args)
            expected = op(*args)
            self.assertEqual(len(actual), len(expected))
            for a,b in zip(actual,expected):
                torch.testing.assert_close(a, b, check_stride=True)
                self.assertEqual(a.storage_offset(), b.storage_offset())
                self.assertEqual(a.untyped_storage().data_ptr(), x.untyped_storage().data_ptr())

    def test_fx_graph_shares_results_and_feeds_multiple_consumers(self):
        from torch.fx.experimental.proxy_tensor import make_fx
        aten = torch.ops.aten

        def model(x):
            y = aten._softmax.default(x, -1, False)
            return y, aten.mul.Tensor(y, y)

        def decomposed(x):
            with primitive_fission('softmax'):
                return model(x)

        with torch.no_grad():
            x = torch.randn(4, 13)
            graph = make_fx(decomposed)(x)
            nodes = list(graph.graph.nodes)
            self.assertNotIn(aten._softmax.default, [n.target for n in nodes])
            exp, = [n for n in nodes if n.target == aten.exp.default]
            self.assertEqual(len(exp.users), 2)
            div, = [n for n in nodes if n.target == aten.div.Tensor]
            self.assertEqual(len(div.users), 2)
            torch.testing.assert_close(graph(x), model(x))

    def test_only_complete_private_rows_contract(self):
        from triton.experimental.graph_fusion._primitive_fission import contract_row_region
        aten = torch.ops.aten
        for condition in ('private', 'exported_stat', 'interleaved', 'reordered'):
            with self.subTest(condition=condition):
                graph = torch.fx.Graph()
                x = graph.placeholder('x')
                first = graph.call_function(aten.neg.default, (x,))
                if condition == 'interleaved':
                    graph.call_function(aten.zero_.default, (x,))
                last = graph.call_function(aten.neg.default, (first,))
                graph.output((last, first) if condition == 'exported_stat' else (last, last))
                ops = [last, first] if condition == 'reordered' else [first, last]
                result = contract_row_region(graph, ops, [x], aten.clone.default, (x,))
                self.assertEqual(result is not None, condition == 'private')
                graph.lint()
                if condition == 'private':
                    v = torch.randn(3, 7)
                    for output in torch.fx.GraphModule(torch.nn.Module(), graph)(v):
                        torch.testing.assert_close(output, v)

    def test_no_p800_single_output_route_for_cpu_or_native_statistics(self):
        from triton.experimental.graph_fusion._primitive_fission import p800_row_call
        aten = torch.ops.aten
        x = torch.randn(3, 7)
        for op, args in ((aten.softmax.int, (x, -1)), (aten.layer_norm.default, (x, [7])),
                         (aten.native_layer_norm.default, (x, [7], None, None, 1e-5)),
                         (aten.log_softmax.int, (x, -1))):
            self.assertIsNone(p800_row_call(op, args, {}))

    def test_unselected_and_out_variants_stay_opaque(self):
        x = torch.ones(5)
        def unexpected(*args):
            self.fail('unexpected partial expansion')
        self.assertIs(decompose(torch.ops.aten.softmax.int, (x, -1), {}, unexpected, ('split',)), NotImplemented)
        self.assertIs(decompose(torch.ops.aten.gelu.out, (x,), {'out':x}, unexpected), NotImplemented)


if __name__ == '__main__':
    unittest.main()
