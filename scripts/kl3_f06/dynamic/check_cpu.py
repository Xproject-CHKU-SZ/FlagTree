"""Offline regression on the same Torch and F06 release. No device visibility."""
import os
import json
import torch
import f06

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
f06.activate()
assert f06.verify() == 147
from tensor_entry import bind
from model_policy import reject_or_raise
from task_compat import policies, controls
from triton.experimental.graph_fusion._p800_candidate_capture import shared_candidate_capture, compile_forward
from triton.experimental.graph_fusion._model_inductor import native_inductor_backend

torch.manual_seed(951)
torch.set_num_threads(1)
torch.set_grad_enabled(False)
limits = lambda: (torch._dynamo.config.recompile_limit, torch._dynamo.config.accumulated_recompile_limit)
before = limits()
assert before == (8, 256)


class Encoder(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.linear = torch.nn.Linear(4, 4)
        self.register_buffer('shift', torch.arange(4).float())

    def forward(self, features):
        ids, mask = features['input_ids'], features['attention_mask']
        hidden = ids.float().unsqueeze(-1) + self.shift
        return self.linear(hidden) * mask.unsqueeze(-1)

    def encode(self, items):
        return self(items)


class EmbeddingModel:
    def __init__(self):
        self.model = Encoder().eval()

    def forward(self, batch):
        return self.model.encode(batch)


def data(b, s, noncontig=False):
    x = torch.randint(200, (s, b)).T if noncontig else torch.randint(200, (b, s))
    return {'input_ids': x, 'attention_mask': torch.randint(2, (b, s))}


class OpenClipModel:
    class Towers(torch.nn.Module):
        def encode_text(self, x, normalize=True):
            return x.cos() if normalize else x

        def encode_image(self, x, normalize=True):
            return x.sin() if normalize else x

    def __init__(self):
        self.model = self.Towers().eval()

    def encode_texts(self, texts):
        return self.model.encode_text(torch.arange(len(texts)*len(texts[0])).float().view(len(texts), -1))

    def encode_images(self, images):
        return self.model.encode_image(torch.arange(len(images)*12).float().view(len(images), 3, 2, 2))

    def forward(self, pair):
        return self.encode_texts(pair[0]), self.encode_images(pair[1])


def run():
    a = EmbeddingModel()
    def passthrough(gm, xs):
        return gm.forward
    sample = data(4, 4)
    # End a real shared static capture first. New dynamic routes must not
    # consult that closed context, including on the ninth new length.
    with shared_candidate_capture():
        old = compile_forward(a.model.forward, backend=passthrough, dynamic=False)
        torch.testing.assert_close(old(sample), a.forward(sample))
    stats = {}
    raw = a.model.forward
    run = bind(a, 'forward', passthrough, stats)
    for i in range(320):
        x = data(3 if i == 319 else 4, 4+i%73)
        out = run(x)
        assert torch.equal(out, a.forward(x))
        assert all(not hasattr(t, '_dynamo_weak_dynamic_indices') for t in x.values())
        assert a.model.forward == raw and 'forward' not in vars(a.model)
    m = stats['forward']['methods']['forward']
    assert m['without_graph'] == 0 and len(m['builds']) == 1, str(m)[:500]
    normal = dict(calls=m['calls'], warm=m['warm'], builds=len(m['builds']), symbols=m['builds'][0]['symbols'])
    for x in (data(1, 4), data(4, 1), data(5, 7, True)):
        assert torch.equal(run(x), a.forward(x))
    assert 1 < len(m['builds']) <= 4 and m['without_graph'] == 0
    # Independent alternatives must not share even the same method's frame.
    others = []
    for i in range(12):
        row = {}
        alt = bind(a, 'forward', passthrough, row)
        assert torch.equal(alt(sample), a.forward(sample))
        assert row['forward']['methods']['forward']['builds'][0]['executions'] == 1
        others.append(alt)
    with torch.no_grad():
        a.model.shift.add_(20.)
    assert torch.equal(run(sample), a.forward(sample))
    assert m['calls'] == 324 and m['without_graph'] == 0
    # Two real CPU Inductor evaluations must not return an old input's output.
    logs, proof = [], {}
    fn = bind(a, 'forward', native_inductor_backend(audit=logs, environment_key='cpu'), proof)
    for n in (7, 17, 9, 44, 63, 133, 119, 32, 6, 155):
        b = data(16, n)
        torch.testing.assert_close(fn(b), a.forward(b), atol=1e-4, rtol=1e-5)
    native = proof['forward']['methods']['forward']
    assert native['without_graph'] == 0 and len(native['builds']) == 1, str(native)[:500]
    clip = OpenClipModel()
    tower = {}
    for name in ('forward', 'encode_texts', 'encode_images'):
        entry = bind(clip, name, passthrough, tower)
        for n in range(2, 42):
            texts, images = [str(n)*n]*4, [object()]*(2+n%12)
            x = {'forward': (texts, images), 'encode_texts': texts, 'encode_images': images}[name]
            torch.testing.assert_close(entry(x), getattr(clip, name)(x), rtol=0, atol=0)
    rows = [v for r in tower.values() for v in r['methods'].values()]
    assert all(v['warm'] == 39 and not v['without_graph'] for v in rows)
    reject_or_raise(RuntimeError('No whole-graph candidate passed FP32 validation: mismatch'))
    for reason in ('No whole-graph candidate passed FP32 validation: NoC timeout', 'unrelated'):
        try:
            reject_or_raise(RuntimeError(reason))
        except RuntimeError:
            pass
        else:
            raise AssertionError('swallowed error ' + reason)
    assert policies([dict(policy='inductor_p800_subgraph_layout'),dict(policy='inductor_native')]) == [dict(policy='inductor_native')]
    return dict(version=f06.__version__, limits=limits(), dynamic=normal, private_trials=len(others),
                guarded_variants=len(m['builds']), native=native, towers=[v['warm'] for v in rows])


if __name__ == '__main__':
    settings = {}
    with controls(settings):
        result = run()
    assert before == limits()
    print(json.dumps(dict(result, settings=settings)))
