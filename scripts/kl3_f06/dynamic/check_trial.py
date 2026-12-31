# Append to check_cpu.py's test fixtures. This uses the actual generated Trial.
import ctypes
from types import SimpleNamespace
from model_search import Trial, candidate_specs
from triton.experimental.graph_fusion import _model_inductor as ind

tol = dict(atol=.0003, rtol=.0003)
adapter = EmbeddingModel()
profiler = SimpleNamespace(pr32_count=ctypes.CFUNCTYPE(ctypes.c_uint64)(lambda: 0))
x = data(16, 7)
ref = adapter.forward(x)
original = ref.clone()
evidence = {}
with controls({}):
    variants = policies(list(candidate_specs('float32', {}, ind)))
    instances = [Trial(spec, adapter, [adapter.model], {'forward': (ref, ref, x)},
                       dict(dtype='float32'), profiler, {'forward': 320}, tol) for spec in variants]
    for s in [7, 18, 153, 119, 155, 27, 32, 64, 162, 195, 7]:
        case = data(16, s)
        want = adapter.forward(case)
        for trial in instances:
            y = trial.invoke('forward', case)
            torch.testing.assert_close(y, want, **tol)
    for trial in instances:
        m = trial.boundaries['forward']['methods']['forward']
        assert m['warm'] == 10 and len(m['builds']) == 1 and m['without_graph'] == 0
        assert len(trial.proof.graphs) == 1 and not trial.proof.graphs[0]['cuda']
        evidence[trial.plan['id']] = dict(count=m['calls'], warm=m['warm'], fx=trial.proof.graphs[0]['fx'])
assert len(evidence) == 2 and torch.equal(original, ref)
print(json.dumps(dict(version=f06.__version__, trials=evidence, cpu_only=True)))
