import unittest
from unittest.mock import patch

import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_attention_route as attention
from triton.experimental.graph_fusion import _p800_layout_candidates as candidates


def projection(p, v, w, b):
    return torch.ops.aten.linear.default((p @ v).transpose(1, 2).contiguous().flatten(2), w, b)


def observe(fn, shapes):
    graph = fx.symbolic_trace(fn)
    mode = FakeTensorMode()

    class Populate(fx.Interpreter):
        def run_node(self, node):
            value = super().run_node(node)
            if isinstance(value, torch.Tensor):
                node.meta['val'] = FakeTensor(mode, value, torch.device('cuda:0'))
            return value

    Populate(graph).run(*(torch.empty(shape, device='meta') for shape in shapes))
    examples = [n.meta['val'] for n in graph.graph.nodes if n.op == 'placeholder']
    return graph, examples


class LayoutBoundaryTests(unittest.TestCase):
    shapes = [(2, 3, 17, 23), (2, 3, 23, 32), (19, 96), (19,)]

    def test_actual_observation_preserves_fused_product_on_any_shape(self):
        def marked(q, k, v, mask, w, bias):
            probabilities = torch.softmax((q @ k.transpose(-1, -2)) * 0.25 + mask, -1)
            return projection(probabilities, v, w, bias)

        for queries, keys in [(7, 11), (17, 23)]:
            with self.subTest(queries=queries, keys=keys):
                graph, examples = observe(marked, [(2,3,queries,16),(2,3,keys,16),(2,3,keys,32),
                                                    (2,1,1,keys),(19,96),(19,)])
                product = next(iter(candidates.layout.discover(graph.graph)))
                def inspect(probe, xs, inner_compile, config_patches):
                    self.assertIn('attention_route_probe', probe.code)
                    # Simulate Inductor's observed SDPA+getitem when the device matcher fires.
                    local = fx.Graph()
                    arg = local.placeholder('inputs')
                    out = local.call_function(torch.ops.aten._scaled_dot_product_efficient_attention.default,
                                              (arg,arg,arg,None,False))
                    import operator
                    value = local.call_function(operator.getitem, (out,0))
                    tag = local.call_function(attention._marker._opoverload,(value,0))
                    local.output(tag)
                    return inner_compile(fx.GraphModule({},local),xs)
                with patch('torch._inductor.compile_fx.compile_fx', side_effect=inspect):
                    proposals, excluded = candidates.discover(graph, examples)
                self.assertFalse(proposals)
                self.assertEqual(excluded[product], 'aten._scaled_dot_product_efficient_attention.default')
                self.assertNotIn('attention_route_probe', graph.code)
                self.assertNotIn('matrix_output_layout', graph.code)

    def test_mixed_graph_keeps_other_products_and_reuses_observation(self):
        def two(p,v,w,b):
            return projection(p,v,w,b), projection(p+1,v,w,b)

        graph, examples = observe(two, self.shapes)
        first, second = candidates.layout.discover(graph.graph)
        rows = dict(a=dict(product=first, decision='original_fused', target='aten._scaled_dot_product_flash_attention.default'),
                    b=dict(product=second, decision='explicit', producer='aten.bmm.default'))
        with patch.object(candidates, 'probe_products', side_effect=AssertionError('redundant probe')):
            proposals, excluded = candidates.discover(graph, examples, attention_routes=rows)
        self.assertEqual(set(proposals), set(candidates.ROUTES))
        self.assertEqual(set(excluded), {first})
        self.assertTrue(all(set(group) == {second} for group in proposals.values()))

    def test_composition_keeps_distinct_layouts_on_two_uneven_subgraphs(self):
        def two(p, v, w, b, p2, v2, w2, b2):
            return projection(p, v, w, b), projection(p2, v2, w2, b2)

        shapes = self.shapes + [(2, 3, 7, 11), (2, 3, 11, 16), (13, 48), (13,)]
        graph, examples = observe(two, shapes)
        p1, p2 = candidates.layout.discover(graph.graph)
        observed = {p: dict(product=p, decision='explicit') for p in (p1, p2)}
        sites, _ = candidates.discover(graph, examples, (candidates.COMPOSE,), observed)
        self.assertEqual(set(sites[candidates.COMPOSE]), {p1, p2})

        def layout_trials(gm, sites, args, tolerance, rows, compile_region):
            for site, values in sites.items():
                rows.append(dict(sites=[site], orders={'direct': values.orders[0]},
                                 median_us={'original': 30, 'direct': 20 if site == p1 else 35}))
            return {}, {}, {}

        def tile_trials(gm, sites, args, tolerance, rows, compile_region):
            for site, group in sites.items():
                rows.append(dict(sites=[group.nodes], plans=[{'tile': (16, 32), 'validated': True},
                                                              {'tile': (32, 32), 'validated': True},
                                                              {'tile': (64, 128)}],
                    median_us={'original': 50, '16x32': 65 if site == p1 else 30, '32x32': 55, '64x128': 1}))
            return {}, {}

        def region_compiler(*args):
            raise AssertionError('this test supplies local timing receipts')

        audit = dict(rejected=[], candidate_regions={})
        with patch.object(candidates.layout, 'choose', side_effect=layout_trials), \
                patch.object(candidates.joint, 'choose', side_effect=tile_trials):
            calls = candidates.compile_plans(graph, examples, examples, sites, region_compiler, {}, audit,
                                             compile_candidate=lambda graph, examples, audit: graph)
        self.assertIn(candidates.COMPOSE, calls)
        rows = audit['candidate_regions'][candidates.COMPOSE]
        self.assertEqual([(row['kind'], row.get('producer') or row['nodes'][0]) for row in rows],
                         [('matrix_output_layout', p1), ('joint_product_projection', p2)])
        self.assertLessEqual(len(calls), 3)
        self.assertFalse(audit['rejected'])
        self.assertNotIn('tiled_product_projection', graph.code)

        class ReferenceOps(fx.Interpreter):
            def call_function(self, target, args, kwargs):
                if target == candidates.layout.product:
                    p, v, order = args
                    return (p @ v).permute(*order).contiguous()
                if target == candidates.joint.project:
                    p, v, weight, bias, bm, bn = args
                    return projection(p, v, weight, bias)
                return super().call_function(target, args, kwargs)

        actual_inputs = [torch.randn(shape) for shape in shapes]
        expected = graph(*actual_inputs)
        for plan in calls.values():
            torch.testing.assert_close(ReferenceOps(plan).run(*actual_inputs), expected, atol=0, rtol=0,
                                       check_stride=True)

    def test_composition_does_not_replay_writable_storage(self):
        def mutable(p, v, w, b):
            result = projection(p, v, w, b)
            p.add_(1)
            return result
        graph, examples = observe(mutable, self.shapes)
        sites = candidates.layout.discover(graph.graph)
        observed = {p: dict(product=p, decision='explicit') for p in sites}
        self.assertTrue(sites)
        proposals, _ = candidates.discover(graph, examples, (candidates.COMPOSE,), observed)
        self.assertFalse(proposals)

    def test_exposed_product_cannot_be_absorbed_and_failed_probe_keeps_original(self):
        def escapes(p,v,w,b):
            product = p @ v
            return product, torch.ops.aten.linear.default(product.transpose(1,2).contiguous().flatten(2),w,b)
        graph, examples = observe(escapes, self.shapes)
        with patch.object(candidates, 'probe_products', side_effect=AssertionError('unneeded probe')) as probe:
            self.assertEqual(candidates.discover(graph, examples), ({},{}))
        probe.assert_not_called()
        graph, examples = observe(projection, self.shapes)
        with patch.object(candidates, 'probe_products', side_effect=RuntimeError('AOT unavailable')):
            proposed, excluded = candidates.discover(graph, examples)
        self.assertFalse(proposed)
        self.assertTrue(any('AOT unavailable' in error for error in excluded.values()))

    def test_real_cpu_inductor_reports_unfused_product(self):
        graph = fx.symbolic_trace(lambda x, y: (torch.matmul(x, y),))
        product = next(n for n in graph.graph.nodes if n.target == torch.matmul)
        with torch.no_grad():
            actual = attention.probe_products(graph, [torch.randn(3,4),torch.randn(4,5)], {product.name})
        fused, operator_name = actual[product.name]
        self.assertIsNone(fused)
        self.assertIn('mm', operator_name)

    def test_normal_fp32_entry_and_explicit_native(self):
        graph, examples = observe(lambda x: (x + 1,), [(3,4)])
        routes = set(models.DEFAULT_P800_INDUCTOR_CANDIDATES)
        self.assertEqual(routes, {'inductor_native','inductor_p800_tuned','inductor_p800_row_producers',*candidates.ROUTES})
        with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
                patch.object(models, '_select_p800_graph', return_value=graph.forward) as select:
            backend = models.inductor_backend(tolerance=dict(rtol=0,atol=0), environment_key='default', audit=[])
            backend(graph,examples)
            self.assertEqual(select.call_args.args[2],routes)
        with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
                patch.object(models,'compile_native_inductor', return_value=graph.forward) as native, \
                patch.object(models,'_tuned_compiler', side_effect=AssertionError('native has no competitors')):
            lower = models.inductor_backend(tolerance=dict(rtol=0,atol=0), environment_key='native',audit=[],
                                            candidate_names=['inductor_native'])
            self.assertEqual(lower(graph,examples),graph.forward)
            native.assert_called_once()

    def test_no_proposed_layout_delegates_to_original_once(self):
        graph, examples = observe(lambda x: (x+1,), [(3,4)])
        log = []
        with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800',return_value=True), \
                patch.object(candidates,'compile_plans',side_effect=AssertionError('no eligible region')), \
                patch.object(graph,'forward',wraps=graph.forward) as body:
            from unittest.mock import Mock
            fallback = Mock(return_value=body)
            backend = models.guarded_layout_backend(route=candidates.CONSUMER, tolerance=dict(atol=0,rtol=0),
                                                     audit=log,environment_key='layout',fallback=fallback)
            self.assertIs(backend(graph,examples),body)
            fallback.assert_called_once()
        self.assertIs(log[-1]['layout_changed'],False)
        self.assertEqual(log[-1]['layout_proposals'],[])

    def test_global_timing_rejects_wrong_result_and_can_choose_plain_graph(self):
        record = dict(rejected=[], candidate_regions={})
        def propose(args):
            return {'fast_wrong': lambda x: x + 1, 'slow_layout': lambda x: x.clone()}
        def measure(functions, inputs, **kw):
            self.assertEqual(set(functions), {'plain', 'slow_layout'})
            return {'plain': [1,2,3], 'slow_layout': [7,8,9]}
        select = models._SelectGraph({'plain': lambda x: x.clone()}, lambda x: x.clone(),
                                     dict(atol=0,rtol=0),record,propose=propose)
        with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end',
                                    side_effect=measure) as timer:
            self.assertEqual(select(torch.tensor(1.)).item(), 1.)
            self.assertEqual(select(torch.tensor(3.)).item(), 3.)
        timer.assert_called_once()
        self.assertEqual(record['route'], 'plain')
        self.assertEqual(record['rejected'][0]['route'], 'fast_wrong')


if __name__ == '__main__':
    unittest.main()
