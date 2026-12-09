import gc
import weakref

import torch
from triton.experimental.graph_fusion import _p800_candidate_capture as capture


def test_temporary_input_and_dropped_route_can_be_collected():
    refs = {}
    class Artifact:
        def apply(self, fn, args):
            return fn(*args)
    def compiler(name):
        def lower(gm, examples):
            artifact = Artifact()
            refs[name] = weakref.ref(artifact)
            def run(*args):
                return artifact.apply(gm, args)
            return run
        return lower
    def model(x):
        return x.cos()
    with torch.no_grad(), capture.shared_candidate_capture():
        best = capture.compile_forward(model, backend=compiler('best'))
        other = capture.compile_forward(model, backend=compiler('other'))
        x = torch.arange(6.)
        x_ref = weakref.ref(x)
        torch.testing.assert_close(best(x), torch.cos(x))
        torch.testing.assert_close(other(x), torch.cos(x))
        del x, other
        gc.collect()
        print('CAPTURE_LIFETIME temporary_input_released', x_ref() is None, 'loser_released', refs['other']() is None)
        assert x_ref() is None
        assert refs['other']() is None
        assert refs['best']() is not None
        new = torch.ones(6)
        torch.testing.assert_close(best(new), torch.cos(new))


def test_delayed_compiler_preserves_rng_and_serializes_global_hooks():
    import random
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    def model(x):
        return x.sin()+2
    protected = threading.Lock()
    running = [0]
    peak = [0]
    def lower(graph, args):
        with protected:
            running[0] += 1
            peak[0] = max(peak[0], running[0])
        torch.rand(8)
        random.random()
        time.sleep(0.04)
        with protected:
            running[0] -= 1
        return graph
    samples = [torch.ones(3), torch.ones(8)]
    with torch.no_grad(), capture.shared_candidate_capture():
        original = capture.compile_forward(model, backend=lambda gm, xs: gm)
        for x in samples:
            original(x)
        candidate = capture.compile_forward(model, backend=lower)
    cpu_rng = torch.get_rng_state()
    python_rng = random.getstate()
    def invoke(x):
        with torch.no_grad():
            return candidate(x)
    with ThreadPoolExecutor(2) as executor:
        out = list(executor.map(invoke, samples))
    assert peak == [1]
    assert torch.equal(cpu_rng, torch.get_rng_state())
    assert python_rng == random.getstate()
    for y,x in zip(out, samples):
        torch.testing.assert_close(y, model(x))


def test_writable_buffer_and_parameter_replacement_after_graph_break():
    class Stateful(torch.nn.Module):
        def __init__(self, value):
            super().__init__()
            self.w = torch.nn.Parameter(torch.tensor(value))
            self.register_buffer('buf', torch.zeros(1))
        def forward(self, x):
            self.buf.add_(x.sum())
            torch._dynamo.graph_break()
            return x * self.w + self.buf
    with torch.no_grad(), capture.shared_candidate_capture():
        compiled_models = [Stateful(1.), Stateful(3.)]
        eager_models = [Stateful(1.), Stateful(3.)]
        calls = [capture.compile_forward(m.forward, backend=lambda gm, xs: gm) for m in compiled_models]
        x = torch.ones(3)
        for i in (0, 1, 0, 1):
            compiled_models[i].w.add_(0.25)
            eager_models[i].w.add_(0.25)
            torch.testing.assert_close(calls[i](x), eager_models[i](x))
            torch.testing.assert_close(compiled_models[i].buf, eager_models[i].buf)
        for m in (compiled_models[1], eager_models[1]):
            m.w = torch.nn.Parameter(torch.tensor(-7.))
        torch.testing.assert_close(calls[1](x), eager_models[1](x))
        torch.testing.assert_close(compiled_models[1].buf, eager_models[1].buf)
