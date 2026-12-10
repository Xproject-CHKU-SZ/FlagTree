import unittest
from unittest.mock import patch

import torch

from triton.experimental.graph_fusion import _model_inductor as lowering
from triton.experimental.graph_fusion import _p800_guard_combinations as combinations
from triton.experimental.graph_fusion._p800_layout_candidates import COMPOSE
from triton.experimental.graph_fusion._whole_model_selection import select_p800_inference_paths


class SubgraphSelectionTests(unittest.TestCase):
    def test_both_cross_shape_plans_reuse_validated_guards_and_full_output_gate(self):
        audit, measured, compiles, runs = {}, [], [], []
        inputs = torch.ones(4), torch.ones(9)
        def backend(tolerance, environment, kinds=(), schedule=None):
            def compile_graph(gm, examples, log):
                log.append(dict(p800_inputs=True, layout_proposals=[COMPOSE], subgraph_schedule_eligible=True))
                width = examples[0].numel()
                compiles.append((width, schedule))
                def run(x):
                    runs.append((width, schedule))
                    return x.sin()
                return run
            return compile_graph

        def prepare(name):
            if name != COMPOSE:
                return lambda xs: tuple(x.sin() for x in xs), {COMPOSE}, False
            log = []
            gm = torch.fx.symbolic_trace(torch.nn.Sigmoid())
            build = lowering.guarded_subgraph_backend(tolerance=dict(atol=0., rtol=0.),
                                                      environment_key='test', audit=log)
            parts = [build(gm, [x]) for x in inputs]
            def complete(xs):
                return tuple(fn(x) for fn, x in zip(parts, xs, strict=True))
            complete(inputs)
            return complete, set(), True

        def segment_times(fns, args, **options):
            # Both captures locally favor the same plan.
            return {name: [1. if name == 'global' else 2.] * options['count'] for name in fns}

        def full_times(fn, args, count):
            runs.clear()
            fn(*args)
            actual = tuple(s for width, s in runs)
            measured.append(actual)
            return [10 if actual == ('auto', 'global') else 20] * count

        def validate(outputs):
            for x, actual in zip(inputs, outputs, strict=True):
                torch.testing.assert_close(actual, x.sin())

        with torch.no_grad(), patch.object(lowering, '_tuned_compiler', backend), \
                patch.object(lowering, '_layout_proposals', return_value={}), \
                patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', segment_times), \
                patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', full_times):
            call, route = select_p800_inference_paths(prepare, inputs, validate, audit)
            self.assertEqual(route, COMPOSE + '__small_auto_large_global')
            self.assertIn(('global', 'auto'), measured)
            self.assertIn(('global', 'global'), measured)
            self.assertEqual(len(compiles), 6)
            self.assertTrue(all(len(item['raw_seconds']) == 12 for item in audit['candidates'].values()))
            runs.clear()
            validate(call(inputs))
            self.assertEqual(runs, [(4, 'auto'), (9, 'global')])
            self.assertEqual(combinations._overrides.get(), None)

    def test_bad_output_to_input_alias_rejected_before_timing(self):
        x = torch.arange(4.)
        record = dict(subgraph_candidate_family=COMPOSE, candidate_regions={}, rejected=[])
        choice = lowering._SelectGraph({'borrowed': lambda t: t, 'fresh': lambda t: t.clone()},
                                       lambda t: t, dict(atol=0., rtol=0.), record)
        def timing(functions, args, **options):
            self.assertEqual(set(functions), {'borrowed'})
            return {'borrowed': [1.] * 32}
        with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', timing):
            self.assertIs(choice(x), x)
        self.assertIn('storage relationship with an input', record['rejected'][0]['error'])

    def test_private_writes_and_original_side_effects_are_distinguished(self):
        def private(x, y):
            prod = x * y
            return prod.relu_().log1p_()
        def external(x, y):
            return x.view(-1).add_(y)
        self.assertEqual(lowering._calibration_writes(torch.fx.symbolic_trace(private).graph,
                         recognize_functional_allocations=True), ([], []))
        self.assertEqual(lowering._calibration_writes(torch.fx.symbolic_trace(external).graph,
                         recognize_functional_allocations=True)[0], [0])
        random_graph = torch.fx.symbolic_trace(lambda x: torch.randn_like(x) + x)
        self.assertTrue(combinations.uses_randomness(random_graph.graph))

    def test_precision_retry_discards_replaced_guards(self):
        with combinations.collect_guards() as search:
            stale = combinations.Guard({})
            stale.observe({'auto': lambda: None, 'global': lambda: None}, 'auto')
            self.assertIn(stale, search.available)
            combinations.begin_guard_attempt()
            self.assertFalse(search.available)
            self.assertEqual(search.variants(lambda: None, COMPOSE, {}), {})

    def test_device_execution_fault_stops_before_trying_a_second_candidate(self):
        x = torch.tensor(2.)
        record = dict(candidate_regions={}, rejected=[])
        first = RuntimeError('xpuLaunchKernel(...) -> Exception in kernel execution(err_code: -714)')
        reactions = []
        def fail(x):
            raise first
        choice = lowering._SelectGraph({'new': fail, 'untouched': lambda t: reactions.append(t)},
                                       lambda t: t, {}, record)
        with torch.no_grad(), self.assertRaises(RuntimeError) as caught:
            choice(x)
        self.assertIs(caught.exception, first)
        self.assertFalse(reactions)
        self.assertFalse(record['rejected'])

    def test_ordinary_compilation_rejection_remains_recoverable(self):
        from triton.experimental.graph_fusion._resource_benchmark import raise_if_device_fault
        raise_if_device_fault(RuntimeError('failed to legalize memref.alloc: l1d allocation overflow'))
        raise_if_device_fault(AssertionError('Tensor-likes are not close!'))
        for text in ('CUDA error: unspecified launch failure', '[KERNEL ERROR] 714 (Exception in kernel execution)',
                     'XPUERR_EVENTWAIT'):
            with self.subTest(text=text), self.assertRaises(RuntimeError):
                raise_if_device_fault(RuntimeError(text))
