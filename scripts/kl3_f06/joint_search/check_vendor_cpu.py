"""Run without a visible card in the same pinned torch environment as the P800 evaluator."""
import json
import os
import sys
from pathlib import Path

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
import torch
import f06
f06.activate()
assert f06.verify() == 141
import assess
sys.meta_path.insert(0, assess.Guard())

from vendor_only import VendorSelection, EAGER, GROUPED, forbid_generated_kernels
from triton.compiler.compiler import CompiledKernel
from triton.runtime.jit import JITFunction
from torch import nn

forbid_generated_kernels()
from torch._inductor import compile_fx
for launch in (JITFunction.run, CompiledKernel.run, CompiledKernel._init_handles,
               torch._inductor.compile, compile_fx.compile_fx):
    try:
        launch(None)
    except RuntimeError as error:
        assert 'Generated kernels' in str(error)
    else:
        raise AssertionError('Unexpected available compiler or launcher')


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.projections = nn.ModuleList(nn.Linear(16, d) for d in (16, 16, 8))

    def forward(self, x):
        return tuple(proj(x) for proj in self.projections)


class Adapter:
    def __init__(self, dtype):
        self.model = Encoder().to(dtype).eval()

    def forward(self, x):
        return self.model(x)

    encode_texts = forward
    encode_images = forward


@torch.no_grad()
def exercise(dtype):
    adapter = Adapter(dtype)
    trial = VendorSelection(cpu=True)
    trial.bind([adapter.model])
    trial.route = GROUPED
    audit = []
    sizes = [3, 6, 8, 11, 14, 17, 23, 28, 32, 36, 48, 51, 64, 79, 91, 111, 128]
    for entry in ('forward', 'encode_texts', 'encode_images'):
        fn = trial.tower(adapter, entry, audit)
        for width in sizes:
            x = torch.randn(2, width, 16, dtype=dtype)
            ref = adapter.forward(x)
            y = fn(x)
            torch.testing.assert_close(y, ref)
            assert all(t.is_contiguous() for t in y) and 'forward' not in vars(adapter.model)
        adapter.model.projections[1].bias.add_(1.)
        torch.testing.assert_close(fn(x), adapter.forward(x))
    assert all(g['widths']==[3] and g['saved_linear_calls']==2 for g in trial.graphs)
    counts = trial.counts()
    assert counts == dict(graphs=1, calls=54, warm=53, without_graph=0), counts
    trial.route = EAGER
    assert trial.tower(adapter, 'forward', audit) == adapter.forward
    trial.route = 'joint/invalid'
    try:
        trial.tower(adapter, 'encode_images', audit)
    except ValueError:
        pass
    else:
        raise AssertionError('Unexpected route accepted')
    state = dict(audit=[])
    def check(name, output, args, kwargs):
        torch.testing.assert_close(output, adapter.forward(*args, **kwargs))
    real = VendorSelection(cpu=True)
    selected, name = real.select(adapter, {0: adapter.model}, x, check, {}, state, lambda: None)
    torch.testing.assert_close(selected(x), adapter.forward(x))
    assert name in (EAGER, GROUPED)
    assert set(state['segmented_execution']['public_selection']['mean_seconds']) == {EAGER, GROUPED}
    return dict(dtype=str(dtype), lengths=len(sizes), counts=counts, entries=list(a['entry'] for a in audit[:3]),
                selection_candidates=[EAGER, GROUPED], updated_weights=True)


torch.manual_seed(7351)
tests = [exercise(dtype) for dtype in (torch.float32, torch.float16)]
assert not assess.BLOCKED.intersection(sys.modules)
print(json.dumps(dict(torch=torch.__version__, wheel=f06.__version__, tests=tests,
                      blocked_launchers=5, device=False)))
