import json
import unittest
from unittest.mock import patch

import torch
from torch._inductor.compile_fx import compile_fx
from triton.experimental.graph_fusion import _p800_candidate_capture as capture


class CandidateCaptureTest(unittest.TestCase):
    def test_two_shapes_five_lowerings_one_capture_per_geometry(self):
        class Encoder(torch.nn.Module):
            def forward(self, x):
                return torch.sin(x) + 1

        module = Encoder().eval()
        samples = [torch.randn(3, 7), torch.randn(3, 11)]
        captures = []
        def observe(search, graph, samples):
            captures.append(graph)
            return original(search, graph, samples)
        original = capture._Capture.__call__
        compiled_routes = {}
        calls = {}
        def compiler(route):
            def compile_graph(graph, inputs):
                calls.setdefault(route, []).append(tuple(inputs[0].shape))
                inner = compile_fx(graph, inputs)
                def run(*args):
                    raw = inner(*args)
                    return tuple(t+route for t in raw)
                return run
            return compile_graph
        with torch.no_grad(), patch.object(capture._Capture, '__call__', observe), \
                torch._dynamo.config.patch(recompile_limit=2, suppress_errors=False):
            with capture.shared_candidate_capture():
                for route in range(5):
                    call = capture.compile_forward(module.forward, backend=compiler(route))
                    compiled_routes[route] = call
                    for x in samples:
                        torch.testing.assert_close(call(x), module(x) + route)
            for route in (4,0,3,1,2):
                for x in samples:
                    torch.testing.assert_close(compiled_routes[route](x), module(x) + route)
            self.assertEqual(torch._dynamo.config.recompile_limit, 2)
        print('CANDIDATE_CAPTURE '+json.dumps(dict(limit=2, captures=len(captures), compiled_shapes=calls,
              replayed_routes=[4,0,3,1,2], outputs_checked=20)), flush=True)
        self.assertEqual(len(captures), 2)
        self.assertEqual(calls, {route:[(3,7), (3,11)] for route in range(5)})

    def test_nested_graph_breaks_and_current_parameter_values(self):
        class Split(torch.nn.Module):
            def __init__(self, value):
                super().__init__()
                self.w=torch.nn.Parameter(torch.tensor(value))
            def forward(self, x):
                hidden = x * self.w
                torch._dynamo.graph_break()
                return hidden.sin()
        modules = [Split(1.).eval(), Split(3.).eval()]
        launches=[]
        def compiler(name):
            def lower(graph, inputs):
                def run(*args):
                    launches.append(name)
                    return graph(*args)
                return run
            return lower
        x=torch.tensor([.25,.5])
        with torch.no_grad(), capture.shared_candidate_capture():
            calls=[capture.compile_forward(m.forward,backend=compiler(i)) for i,m in enumerate(modules)]
            verified=[]
            for i in (0,1,1,0):
                launches.clear()
                torch.testing.assert_close(calls[i](x), torch.sin(x * modules[i].w))
                self.assertEqual(launches, [i,i])
                verified.append(list(launches))
            print('CANDIDATE_CAPTURE '+json.dumps(dict(graph_break_launches=verified, module_parameters=[1.,3.])), flush=True)

    def test_stock_backend_identities_exhaust_the_same_guard_budget(self):
        def forward(x):
            return torch.cos(x) - 3
        calls = {}
        def compiler(route):
            def lower(graph, examples):
                calls[route] = calls.get(route, 0) + 1
                return graph.forward
            return lower
        with torch.no_grad(), torch._dynamo.config.patch(recompile_limit=2):
            for route in range(5):
                call = torch.compile(forward, backend=compiler(route), dynamic=False)
                for shape in [(3,5),(3,9)]:
                    x = torch.randn(shape)
                    torch.testing.assert_close(call(x), forward(x))
        print('CANDIDATE_CAPTURE '+json.dumps(dict(stock_limit=2, stock_backend_calls=calls)), flush=True)
        self.assertEqual(calls, {0:2})

    def test_delayed_aot_preserves_dynamic_and_static_input_dimensions(self):
        from types import SimpleNamespace
        from torch._functorch.aot_autograd import process_inputs
        from torch._guards import TracingContext

        def forward(x, y):
            return x + y

        def dimensions(x):
            if isinstance(x, torch.Tensor):
                return tuple((isinstance(d, torch.SymInt), str(d)) for d in x.shape)
            return str(x)

        for dynamic_batch in (False, True):
            with self.subTest(dynamic_batch=dynamic_batch):
                torch._dynamo.reset()
                seen = []

                def lower(graph, inputs):
                    mode = TracingContext.get().fake_mode
                    config = SimpleNamespace(is_export=False, num_params_buffers=0)
                    fake = process_inputs(inputs, config, mode, mode.shape_env)
                    seen.append([dimensions(x) for x in fake])
                    return graph.forward

                with torch.no_grad(), capture.shared_candidate_capture():
                    routes = [capture.compile_forward(forward, backend=lower) for _ in range(2)]
                    for route in routes:
                        # Preserve the values' contract but give the late backend new identities.
                        x, y = torch.randn(32, 23), torch.randn(32, 23)
                        if dynamic_batch:
                            torch._dynamo.mark_dynamic(x, 0)
                            torch._dynamo.mark_dynamic(y, 0)
                        torch.testing.assert_close(route(x, y), forward(x, y))
                self.assertEqual(len(seen), 2)
                self.assertEqual(seen[1], seen[0])
                shape = seen[0][-1]
                self.assertEqual(shape[1], (False, '23'))
                if dynamic_batch:
                    self.assertEqual(shape[0], (True, seen[0][0]))
                else:
                    self.assertEqual(shape[0], (False, '32'))
