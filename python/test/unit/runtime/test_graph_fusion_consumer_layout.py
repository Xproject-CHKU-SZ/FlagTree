import copy
import operator
import unittest
from unittest.mock import patch

import torch
from torch import fx

from triton.experimental.graph_fusion import _p800_consumer_layout as layout
from triton.experimental.graph_fusion._p800_strided_product import product


class ConsumerLayoutTest(unittest.TestCase):
    def graph(self, fn, dtype=torch.float32):
        from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

        gm = fx.symbolic_trace(fn)
        mode = FakeTensorMode()
        class Metadata(fx.Interpreter):
            def run_node(self, node):
                value = super().run_node(node)
                if isinstance(value, torch.Tensor):
                    node.meta['val'] = FakeTensor(mode, value, torch.device('cuda:0'))
                return value
        Metadata(gm).run(torch.empty(2, 3, 17, 23, device='meta', dtype=dtype),
                         torch.empty(2, 3, 23, 32, device='meta', dtype=dtype))
        return gm

    def test_consumer_order_with_private_product(self):
        def clone(x, y):
            return (x @ y).permute(0, 2, 1, 3).clone(memory_format=torch.contiguous_format)
        def dense(x, y):
            return torch.matmul(x, y).transpose(-3, -2).contiguous()
        for fn in (clone, dense):
            gm = self.graph(fn)
            sites = layout.discover(gm.graph)
            self.assertEqual(len(sites), 1)
            self.assertEqual(next(iter(sites.values())).orders, ((0, 2, 1, 3),))

    def test_named_matmul_retains_operand_order(self):
        for fn in (lambda x, y: torch.matmul(other=y, input=x),
                   lambda x, y: torch.matmul(x, other=y),
                   lambda x, y: torch.ops.aten.matmul.default(self=x, other=y),
                   lambda x, y: x.matmul(other=y)):
            gm = self.graph(lambda x, y: fn(x, y).transpose(1, 2).contiguous())
            sites = layout.discover(gm.graph)
            self.assertEqual(len(sites), 1)
            layout.apply(gm, {k: (s, s.orders[0]) for k, s in sites.items()})
            result = next(n for n in gm.graph.nodes if n.target == product)
            self.assertEqual(tuple(n.name for n in result.args[:2]), ('x', 'y'))

    def test_matmul_with_output_or_ambiguous_binding_is_not_pure(self):
        gm = self.graph(lambda x, y: torch.matmul(x, y).transpose(1, 2).contiguous())
        mm = next(n for n in gm.graph.nodes if n.target is torch.matmul)
        for kwargs in ({'out': mm.args[0]}, {'other': mm.args[1]}, {'unknown': True}):
            mm.kwargs = kwargs
            self.assertFalse(layout.discover(gm.graph))

    def test_original_layout_and_shared_values(self):
        def branched(x, y):
            z = x @ y
            return z, z.transpose(1, 2).contiguous()
        def observed_permutation(x, y):
            perm = (x @ y).transpose(1, 2)
            return perm, perm.contiguous()
        def already_dense(x, y):
            return (x @ y).permute(0, 1, 2, 3).contiguous()
        def unsupported_order(x, y):
            return (x @ y).transpose(1, 3).contiguous()
        for fn in (branched, observed_permutation):
            gm = self.graph(fn)
            site, = layout.discover(gm.graph).values()
            self.assertTrue(site.restore_original)
            self.check_plan(fn)
        for fn in (already_dense, unsupported_order):
            self.assertEqual(layout.discover(self.graph(fn).graph), {})
        def half(x, y):
            return (x @ y).permute(0, 2, 1, 3).contiguous()
        self.assertEqual(layout.discover(self.graph(half, torch.float16).graph), {})

    def check_plan(self, fn, device='cpu'):
        gm = self.graph(fn)
        sites = layout.discover(gm.graph)
        name, site = next(iter(sites.items()))
        x = torch.randn(2, 3, 17, 23, device=device)
        y = torch.randn(2, 3, 23, 32, device=device)
        expected = gm(x, y)
        if isinstance(expected, torch.Tensor):
            expected = (expected,)
        alternatives = []
        for order in site.orders:
            alt = copy.deepcopy(gm)
            records = layout.apply(alt, {name: (site, order)})
            self.assertEqual(len(records), 1)
            self.assertEqual(sum(n.target == product for n in alt.graph.nodes), 1)
            self.assertFalse(any(n.target == operator.matmul for n in alt.graph.nodes))
            actual = alt(x, y)
            if isinstance(actual, torch.Tensor):
                actual = (actual,)
            torch.testing.assert_close(actual, expected, check_stride=True, atol=0.0003, rtol=0.0003)
            for i, out in enumerate(actual):
                for j in range(i):
                    self.assertEqual(torch._C._is_alias_of(out, actual[j]),
                                     torch._C._is_alias_of(expected[i], expected[j]))
            alternatives.append(alt)
        return site, alternatives

    def test_compatible_readers_share_one_physical_result(self):
        def fn(x, y):
            z = x @ y
            a = z.transpose(1, 2).contiguous()
            b = z.permute(0, 2, 1, 3).clone(memory_format=torch.contiguous_format)
            return a.sin(), b.cos()
        site, (alt,) = self.check_plan(fn)
        self.assertEqual(len(site.demands), 2)
        self.assertFalse(site.restore_original)
        self.assertFalse(any('contiguous' in str(n.target) for n in alt.graph.nodes))
        readers = next(n for n in alt.graph.nodes if n.target == product).users
        self.assertEqual({n.target for n in readers}, {'sin', 'cos'})

    def test_independent_outputs_and_mutating_consumers(self):
        def independent(x, y):
            z = (x @ y).transpose(1, 2)
            a = z.contiguous()
            b = z.contiguous()
            return a, a, b
        def writable(x, y):
            z = (x @ y).transpose(1, 2)
            a = z.contiguous()
            b = z.contiguous()
            a.add_(2)
            return a, b, b.sin()
        for fn in (independent, writable):
            self.check_plan(fn)

    def test_conflicting_demands_and_original_output(self):
        def fn(x, y):
            z = x @ y
            p = z.transpose(1, 2)
            return z, p, p.contiguous(), z.transpose(0, 1).contiguous()
        site, alts = self.check_plan(fn)
        self.assertEqual(len(alts), 2)
        self.assertTrue(site.restore_original)

    def test_writer_to_raw_result_or_view_blocks_motion(self):
        def fn(x, y):
            z = x @ y
            p = z.transpose(1, 2)
            a = p.contiguous()
            p.add_(2)
            return a, z, p.contiguous()
        self.assertEqual(layout.discover(self.graph(fn).graph), {})

    def test_view_chains_expose_aliases_and_writes(self):
        def returned(x, y):
            z = x @ y
            p = z.transpose(1, 2)
            return z.flatten(), p.contiguous().view(-1), p.contiguous().view(-1)
        def mutated(x, y):
            z = x @ y
            a = z.transpose(1, 2).contiguous()
            z.view(-1).add_(1)
            return a, z.transpose(1, 2).contiguous()
        site, _ = self.check_plan(returned)
        self.assertTrue(site.restore_original)
        self.assertEqual([d.access for d in site.demands], ['returned', 'returned'])
        self.assertEqual(layout.discover(self.graph(mutated).graph), {})

    def test_storage_gate_rejects_wrong_aliases_strides_and_offsets(self):
        a, b = torch.ones(3,3), torch.ones(3,3)
        layout.check_output_storage([a, a.t()], (b, b.t()))
        for wrong, expected in (((a, b), (a, a)), ((a, a.t()), (a, b)), ((a, torch.ones(4,3)[1:]), (a, b))):
            with self.assertRaises(ValueError):
                layout.check_output_storage(wrong, expected)

    def test_each_conflicting_order_reaches_graph_competition(self):
        def fn(x, y):
            z = x @ y
            return z.transpose(1, 2).contiguous(), z.transpose(0, 1).contiguous()
        gm = self.graph(fn)
        sites = layout.discover(gm.graph)
        x, y = torch.randn(2, 3, 17, 23), torch.randn(2, 3, 23, 32)
        timing = dict(winner='original', median_us={'original': 1, 'direct_0213': 2, 'direct_1023': 3})
        with patch.object(layout, 'can_emit', return_value=True), patch.object(layout, '_measure', return_value=timing):
            eligible, winners, alternatives = layout.choose(gm, sites, (x,y), {}, [], None)
        self.assertFalse(winners)
        self.assertEqual(eligible, alternatives['direct_0213'])
        self.assertEqual(set(alternatives), {'direct_0213', 'direct_1023'})

    def test_timing_decides_whether_to_build_an_alternative(self):
        def fn(x, y):
            return (x @ y).transpose(1, 2).contiguous()
        gm = self.graph(fn)
        sites = layout.discover(gm.graph)
        x, y = torch.randn(2, 3, 17, 23), torch.randn(2, 3, 23, 32)
        for winner in ('original', 'direct'):
            rows = []
            with patch.object(layout, 'can_emit', return_value=True), patch.object(
                    layout, '_measure', return_value=dict(winner=winner, median_us={'original': 2, 'direct': 1})) as measure:
                eligible, winners, _ = layout.choose(gm, sites, (x, y), {}, rows, None)
            self.assertEqual(set(eligible), set(sites))
            self.assertEqual(measure.call_count, 1)
            self.assertEqual(rows[0]['winner'], winner)
            self.assertEqual(len(rows[0]['sites']), 1)
            self.assertFalse(any(n.target == product for n in gm.graph.nodes))
            if winner == 'original':
                self.assertFalse(winners)
            else:
                alt = copy.deepcopy(gm)
                records = layout.apply(alt, winners)
                self.assertEqual(len(records), 1)
                self.assertTrue(any(n.target == product for n in alt.graph.nodes))
                self.assertFalse(any(n.target == operator.matmul for n in alt.graph.nodes))
                torch.testing.assert_close(alt(x, y), gm(x, y))


if __name__ == '__main__':
    unittest.main()
