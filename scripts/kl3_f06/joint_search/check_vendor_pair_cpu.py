"""Synthetic CPU-only tests for the measured arm, independent towers and eager isolation."""
import json
import os
import sys

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
import torch
import f06
f06.activate()
import assess
sys.meta_path.insert(0, assess.Guard())
from vendor_only import forbid_generated_kernels, GROUPED, EAGER
from vendor_comparison import Comparison
from torch import nn

forbid_generated_kernels()


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.maps = nn.ModuleList([nn.Linear(16, 8) for _ in range(3)])

    def forward(self, x):
        return tuple(fn(x) for fn in self.maps)

    def get_text_features(self, x):
        return self.maps[0](x)

    def get_image_features(self, x):
        return self.maps[1](x)


class ImageTextModel:
    def __init__(self, dtype):
        self.model = Encoder().to(dtype).eval()

    def forward(self, x):
        return self.model(x)

    def encode_texts(self, x):
        return self.model.get_text_features(x)

    def encode_images(self, x):
        return self.model.get_image_features(x)


@torch.no_grad()
def test(dtype):
    adapter = ImageTextModel(dtype)
    obs = Comparison(cpu=True)
    state = dict(audit=[])
    def validate(name, out, args, kwargs):
        torch.testing.assert_close(out, adapter.forward(*args, **kwargs))
    x = torch.randn(2, 7, 16, dtype=dtype)
    measured, route = obs.select(adapter, {0: adapter.model}, x, validate, {}, state, lambda: None)
    path = state['segmented_execution']
    assert route == GROUPED and path['public_selection']['route'] == GROUPED
    assert path['normal_selection']['route'] == obs.winner
    audit = []
    proof = {}
    for entry in ('forward', 'encode_texts', 'encode_images'):
        candidate = measured if entry == 'forward' else obs.tower(adapter, entry, audit)
        start = obs.snapshot()
        for n in [4, 8, 16, 21, 31, 44, 58, 67, 74, 89, 96, 103, 121, 128, 155, 167, 192]:
            x = torch.randn(2, n, 16, dtype=dtype)
            old = obs.snapshot()
            expected = getattr(adapter, entry)(x)
            assert not any(obs.delta(old).values())
            torch.testing.assert_close(candidate(x), expected)
            assert obs.delta(old)['executions'] == 1
        proof[entry] = obs.delta(start)
        assert proof[entry]['executions'] == proof[entry]['calls'] == 17
        assert proof[entry]['graphs'] <= 1 and not proof[entry]['without_graph']
    assert not any(k in vars(adapter.model) for k in ('forward', 'get_image_features', 'get_text_features'))
    try:
        Comparison(cpu=True).select(adapter, {}, x, validate, {}, dict(audit=[]), lambda: None)
    except RuntimeError as exc:
        assert 'compare eager to itself' in str(exc)
    else:
        raise AssertionError('Accepted an eager-only measurement')
    return dict(dtype=str(dtype), winner=obs.winner, measured=route, entries=proof, rejected_eager_only=True)


torch.manual_seed(4001)
print(json.dumps(dict(torch=torch.__version__, wheel=f06.__version__, device=False,
                      tests=[test(k) for k in (torch.float32, torch.float16)])))
