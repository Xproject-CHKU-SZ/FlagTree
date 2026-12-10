from contextlib import nullcontext
import unittest
from unittest.mock import patch

import torch
from triton.experimental.graph_fusion import _p800_fp32_gelu as gelu
from triton.experimental.graph_fusion import _p800_gelu_plan as plan


class GraphGeluSelection(unittest.TestCase):
    def run_control(self, wrong=False, dtype=torch.float32, shared=False):
        record = {}
        key = ((10,60,4096),(245760,4096,1))
        storage = torch.empty(1, dtype=dtype)
        def body(x):
            active = plan.active_plan.get()
            if active is None:
                return storage.copy_(x) if shared else x.clone()
            sites, forced = active
            if forced is None:
                sites[key] = gelu.vendor_into
            value = x if shared else x.clone()
            if forced is not None and forced.get(key) is gelu.run_into:
                if wrong == 'zero_sign':
                    value = -value
                elif wrong:
                    value = value + 1
            return storage.copy_(value) if shared else value
        def measure(options,*args,**kwargs):
            self.assertEqual(set(options), {'normal','vector'})
            return {'normal':[8,7]*4,'vector':[6,5]*4}
        with torch.no_grad(), patch.object(torch.cuda,'device',return_value=nullcontext()), patch.object(plan,'eligible_graph',return_value=torch.device('cuda:0')), \
             patch.object(torch.cuda,'is_current_stream_capturing',return_value=False), \
             patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end',side_effect=measure):
            from torch._dynamo.eval_frame import innermost_fn
            body._torchdynamo_orig_callable = lambda x: x
            call=plan.select_on_graph(body,None,record)
            self.assertIs(innermost_fn(call), call)
            x=torch.tensor([0. if wrong == 'zero_sign' else 3.],dtype=dtype)
            self.assertTrue(torch.equal(call(x),x))
            self.assertTrue(torch.equal(call(x),x))
        self.assertIsNone(plan.active_plan.get())
        return record['exact_gelu_graph_selection']

    def test_numerically_identical_fast_graph(self):
        self.assertEqual(self.run_control()['selected'],'vector')

    def test_mismatching_output_keeps_normal(self):
        record=self.run_control(wrong=True)
        self.assertEqual(record['selected'],'normal')
        self.assertIn('0:vector',record['rejected'])

    def test_zero_sign_mismatch_keeps_normal(self):
        record = self.run_control(wrong='zero_sign')
        self.assertIn('sign of a zero', record['rejected']['0:vector'])
        self.assertEqual(record['selected'], 'normal')

    def test_distinct_runtime_layouts_can_choose_opposite_implementations(self):
        a = ((10, 60, 4096), (245760, 4096, 1))
        b = ((10, 151, 576), (173952, 1152, 1))
        routes = []
        record = {}
        def call(x):
            state = plan.active_plan.get()
            forced = {}
            if state is not None:
                seen, override = state
                if override is None:
                    seen.update({a: gelu.vendor_into, b: gelu.vendor_into})
                else:
                    forced = override
            routes.append((forced.get(a), forced.get(b)))
            return x
        def measure(options, args, **kwargs):
            options['vector'](*args)
            wins = routes[-1][1] is None
            return {'normal': [3., 3.] * 4, 'vector': [2., 2. if wins else 4.] * 4}
        with torch.no_grad(), patch.object(torch.cuda, 'device', return_value=nullcontext()), \
             patch.object(plan, 'eligible_graph', return_value=torch.device('cuda:0')), \
             patch.object(torch.cuda, 'is_current_stream_capturing', return_value=False), \
             patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', side_effect=measure):
            invoke = plan.select_on_graph(call, None, record)
            invoke(torch.tensor([0.]))
            invoke(torch.tensor([1.]))
        self.assertEqual(routes[-1], (gelu.run_into, None))
        decisions = record['exact_gelu_graph_selection']['layouts']
        self.assertEqual([step['selected'] for step in decisions], ['vector', 'normal'])

    def test_unscoped_output_is_the_reference(self):
        key = ((10, 60, 4096), (245760, 4096, 1))
        audit = {}
        def call(x):
            policy = plan.active_plan.get()
            if policy is None:
                return x.clone()
            seen, forced = policy
            if forced is None:
                plan.observe_site(seen, key, gelu.vendor_into)
            return x + 1
        with torch.no_grad(), patch.object(torch.cuda, 'device', return_value=nullcontext()), \
             patch.object(plan, 'eligible_graph', return_value=torch.device('cuda:0')), \
             patch.object(torch.cuda, 'is_current_stream_capturing', return_value=False):
            prepared = plan.select_on_graph(call, None, audit)
            torch.testing.assert_close(prepared(torch.tensor([3.])), torch.tensor([3.]))
        self.assertIn('0:vector', audit['exact_gelu_graph_selection']['rejected'])

    def test_gelu_overload_packet_keeps_out_and_tanh_outside_graph_candidate(self):
        from torch._subclasses.fake_tensor import FakeTensorMode
        with FakeTensorMode():
            value = torch.empty((1024, 3072), device='cuda')
        graph = torch.fx.Graph()
        x = graph.placeholder('x')
        x.meta['val'] = value
        exact = graph.call_function(torch.ops.aten.gelu, (), {'self': x})
        tanh = graph.call_function(torch.ops.aten.gelu, (), {'self': x, 'approximate':'tanh'})
        out = graph.call_function(torch.ops.aten.gelu, (x,), {'out': x})
        graph.output((exact, tanh, out))
        compiled, regions = gelu.native_graph_candidate(torch.fx.GraphModule({}, graph))
        self.assertEqual([entry['node'] for entry in regions], [exact.name])
        self.assertEqual(len([n for n in compiled.__self__.graph.nodes if n.target is gelu.selected_native]), 1)

    def test_pitched_discovery_preserves_normal_vendor_result(self):
        x = torch.ones(5, 128)[:, :64]
        key = tuple(x.shape), tuple(x.stride())
        observed = {}
        def changed(inp, *, out):
            return out.copy_(inp + 10)
        with patch.object(gelu, 'can_run', return_value=True), \
             patch.object(gelu, 'selected_into', side_effect=AssertionError('changed normal route')):
            expected = gelu.selected_native(x)
            normal = plan.scoped(gelu.selected_native, (observed, None))(x)
            torch.testing.assert_close(normal, expected)
            self.assertIs(observed[key], gelu.vendor_into)
            forced = plan.scoped(gelu.selected_native, (observed, {key: changed}))(x)
            self.assertTrue(torch.equal(forced, x + 10))

    def test_scope_survives_exception(self):
        def fail():
            self.assertIsNotNone(plan.active_plan.get())
            raise ValueError('inner graph')
        with self.assertRaisesRegex(ValueError,'inner graph'):
            plan.scoped(fail,({},gelu.run_into))()
        self.assertIsNone(plan.active_plan.get())

    def test_dense_and_pitched_boundaries(self):
        self.assertTrue(plan.relevant_layout((10,60,4096),(245760,4096,1)))
        self.assertTrue(plan.relevant_layout((10,41,1152),(94464,2304,1)))
        self.assertFalse(plan.relevant_layout((10,50,4096),(204800,4096,1)))

    def test_mutating_a_fresh_tensor_add_keeps_inputs_private(self):
        import operator
        from triton.experimental.graph_fusion._model_inductor import _calibration_writes
        graph=torch.fx.Graph()
        x=graph.placeholder('x')
        x.meta['val']=torch.ones(3)
        y=graph.call_function(operator.add,(x,x))
        y.meta['val']=torch.ones(3)
        graph.output(graph.call_function(operator.iadd,(y,x)))
        self.assertEqual(_calibration_writes(graph,recognize_functional_allocations=True),([],[]))
        direct=torch.fx.Graph()
        x=direct.placeholder('x')
        view=direct.call_method('view',(x,-1))
        direct.output(direct.call_function(operator.iadd,(view,x)))
        self.assertEqual(_calibration_writes(direct,recognize_functional_allocations=True),([0],[]))

    def test_fp16_graph_with_exact_output_can_choose_the_vector(self):
        self.assertEqual(self.run_control(dtype=torch.float16)['selected'], 'vector')

    def test_recycled_output_cannot_hide_vector_mismatch(self):
        record=self.run_control(wrong=True,shared=True)
        self.assertIn('0:vector',record['rejected'])
        self.assertEqual(record['selected'],'normal')

    def test_python_mask_operators_and_true_inplace_writes(self):
        import operator
        from triton.experimental.graph_fusion._model_inductor import _calibration_writes
        from triton.experimental.graph_fusion._inference import _mutation_reason
        graph=torch.fx.Graph()
        left=graph.placeholder('left')
        right=graph.placeholder('right')
        for op, args in ((operator.and_,(left,right)),(operator.or_,(left,right)),
                         (operator.not_,(left,)),(operator.is_,(left,right))):
            self.assertIsNone(_mutation_reason(graph.call_function(op,args)))
        self.assertEqual(_calibration_writes(graph),([],[]))
        graph.output(graph.call_function(operator.iand,(left,right)))
        self.assertEqual(_calibration_writes(graph),([0],[]))

    def test_only_balanced_private_disabled_cuda_scopes_are_replayable(self):
        enter = torch.amp.autocast_mode._enter_autocast
        leave = torch.amp.autocast_mode._exit_autocast
        static = ('cuda', None, False, None)
        for enabled, crossing, escape, omit, expected in (
                (False,False,False,False,4), (True,False,False,False,0),
                (False,True,False,False,0), (False,False,True,False,0),
                (False,False,False,True,0)):
            graph = torch.fx.Graph()
            x = graph.placeholder('x')
            outer = graph.call_function(enter,static)
            inner = graph.call_function(enter,('cuda',None,enabled,None))
            middle = graph.call_function(torch.neg,(x,))
            graph.call_function(leave,(outer if crossing else inner,))
            if not omit:
                graph.call_function(leave,(inner if crossing else outer,))
            graph.output((middle,outer) if escape else middle)
            self.assertEqual(len(plan._balanced_disabled_autocast(graph)),expected)
