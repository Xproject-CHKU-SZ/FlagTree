# Host-only extensions to check_cooperation.py, in the pinned v26 integration.
import ctypes
from model_search import Trial
from task_compat import controls
from ft_generated import selection_scope
from triton.experimental.graph_fusion import _model_inductor as ind

install = hashlib.sha256(open(autotuner.__file__,'rb').read()).hexdigest()
assert install == 'd1a39c95062ff9c974f6b30c59af91b3dd1dc56ce812be5a51b2ab82ec3cabdb'
first=fixture()
second=launches()


class Encoder(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = torch.nn.Linear(128,128).requires_grad_(False)

    def encode(self, x):
        return self(x)

    def forward(self, x):
        return self.proj(x).relu()


class EmbeddingModel:
    def __init__(self):
        self.model = Encoder().eval()

    def forward(self, x):
        return self.model.encode(x)


def integration():
    model = EmbeddingModel()
    target = rt.delegate
    def admit_cpu(gm, ex):
        return target(gm, ex, cpu_test=True)
    def timer(fn, quantiles):
        # A deliberately invalid kernel forces selection of the native path.
        fn()
        return [1.]*3
    def invalid(a, b, out, *args):
        out.fill_(float('nan'))
    env = {}
    stats = {}
    p = NS(pr32_count=ctypes.CFUNCTYPE(ctypes.c_uint64)(lambda:0))
    x = torch.randn(4,18,128)
    ref = model.forward(x)
    cases=[]
    with controls(env), rt.session(stats,bench=timer) as s, selection_scope(), patch.object(
            autotuner,'driver',chip),patch.object(rt,'delegate',admit_cpu),patch.object(ft_tiles,'launch',invalid):
        for policy in ('inductor_native','preserve_operator'):
            trial = Trial(dict(id=policy,policy=policy,precision='original'),model,[model.model],
                          {'forward':(ref,ref,x)},dict(dtype='float32'),p,{'forward':320},dict(atol=.0003,rtol=.0003))
            for n in (18,19,20,21,22,23,24,25,26,27,28):
                value = torch.randn(4,n,128)
                result = trial.invoke('forward',value)
                torch.testing.assert_close(result,model.forward(value),rtol=.0003,atol=.0003)
            metrics = trial.boundaries['forward']['methods']['forward']
            assert metrics['warm']==10 and len(metrics['builds'])==1, metrics
            cases.append(dict(name=policy,warm=metrics['warm'],calls=metrics['calls']))
        assert stats['counters']['vendor_calls']==22 and stats['counters']['hits']==21,stats
        assert stats['counters']['ft_searches']==1
    return dict(cases=cases,stats=stats)

print(json.dumps(dict(cpu=True,version=f06.__version__,torch=torch.__version__,autotuner=install,
                      controls=first,generated=second,integration=integration(),timing='synthetic controls only')))
