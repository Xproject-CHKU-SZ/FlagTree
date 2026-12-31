"""Reproduce late specializations and verify both actual binding boundaries on CPU."""
import os
import json
import torch
import f06

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
f06.activate()
assert f06.verify() == 147
import segmented_execution as seg
from tensor_entry import begin_task, bind, graph_limit
from runtime20 import budget

dyn = torch._dynamo


def settings():
    c = dyn.config
    return (c.recompile_limit, c.accumulated_recompile_limit, c.specialize_float, c.specialize_int)


@torch.compiler.disable
def split(v):
    return v


class Body(torch.nn.Module):
    def forward(self, sample):
        x, n = sample
        return split(x).sin() + n

    def encode(self, sample):
        return self(sample)


class EmbeddingModel:
    def __init__(self):
        self.model = Body().eval()

    def forward(self, sample):
        return self.model.encode(sample)


class Predict:
    def __init__(self):
        self.model = Body().eval()

    def predict(self, sample):
        return self.model(sample)


class RerankerModel:
    def __init__(self):
        self.model = Predict()

    def forward(self, sample):
        return self.model.predict(sample)


def run(idx, name, task, expected, old=False):
    dyn.reset()
    counters = []
    observed = set()

    def backend(graph, examples):
        def execute(*args):
            counters.append(settings()[0])
            return graph.forward(*args)
        return execute

    outer = settings()
    adapter = RerankerModel() if idx == 11 else EmbeddingModel()
    entry = {}
    m = dict(index=idx, model=name, config=dict(tasks=[task]))
    assert begin_task(m) != 'unchanged'
    limit = graph_limit('forward', budget(m, 'forward'))
    assert limit == expected + 1
    f = bind(adapter, 'forward', backend, seg, entry, limit=8 if old else limit)
    for i in range(20 if old else expected):
        x = (torch.arange(13 + (i % 5)).float(), i % 53)
        before = len(counters)
        assert torch.equal(f(x), adapter.forward(x))
        if len(counters) > before:
            observed.add(i)
        assert settings() == outer
    if old:
        assert len(observed) < 20
    else:
        assert len(observed) == expected and set(counters) == {limit}
    return dict(model=name, batches=i + 1, covered=len(observed), binding=entry, restored=True)


with torch.no_grad():
    title = 'NanoMSMARCORetrieval'
    cases = [(7, 'sentence-transformers/all-mpnet-base-v2', title, 320),
             (8, 'Qwen/Qwen3-Embedding-0.6B', title, 320),
             (9, 'intfloat/multilingual-e5-large', title, 320),
             (11, 'BAAI/bge-reranker-v2-m3', 'MIRACLReranking', 2460)]
    rows = [run(*x) for x in cases]
    control = run(*cases[0], old=True)
    print(json.dumps(dict(version=f06.__version__, torch=str(torch.__version__), rows=rows,
                          control=control, scope='CPU synthetic tensor entries with Dynamo graph breaks')))
