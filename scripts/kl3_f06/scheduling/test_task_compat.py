"""CPU controls, never claim hardware coverage from these tests."""
import os
import json
import f06
import torch

assert os.environ['CUDA_VISIBLE_DEVICES'] == os.environ['XPU_VISIBLE_DEVICES'] == ''
f06.activate()
assert f06.verify() == 147
from task_compat import controls, policies
from torch._inductor import config
from unittest.mock import patch

original = torch.nn.functional.scaled_dot_product_attention
native = torch._native_multi_head_attention
record = {}
parts = []
def graph(gm, examples):
    parts.append(len(list(gm.graph.nodes)))
    return gm.forward

def attention(x, bias):
    q = x + 1
    return torch.nn.functional.scaled_dot_product_attention(q, x, x, attn_mask=bias).cos()

torch.manual_seed(42)
with torch.no_grad():
    layer = torch.nn.MultiheadAttention(32, 4, batch_first=True).eval()
    def forward(x):
        x = x + 2.
        return layer(x, x, x, need_weights=False)[0] + 1
    inputs = [torch.randn(n, 17, 32) for n in (32, 8)]
    refs = [forward(x) for x in inputs]
    masks = [(torch.randn(2, 4, n, 8), torch.randn(2, 1, 1, n)) for n in (77, 32, 7)]
    gold = [attention(x, b) for x, b in masks]
    with patch.dict(os.environ, F06_RETEST_MODE='attention'), controls(record):
        call = torch.compile(forward, backend=graph, dynamic=False)
        sdpa = torch.compile(attention, backend=graph, dynamic=True)
        for x, ref in zip(inputs, refs):
            assert torch.equal(call(x), ref)
        for (x, mask), ref in zip(masks, gold):
            assert torch.equal(sdpa(x, mask), ref)
    assert record['mha_calls'] == 2 and record['sdpa_calls'] == 3, record
    assert len(parts) >= 4 and torch._native_multi_head_attention is native
    assert torch.nn.functional.scaled_dot_product_attention is original
    baseline = config.max_autotune_gemm_backends
    with patch.dict(os.environ, F06_RETEST_MODE='bounded_tuning'), controls(record.setdefault('bounded', {})):
        assert config.max_autotune_gemm_backends == 'ATEN' and not config.max_autotune
        assert len(policies([dict(policy=x) for x in ('inductor_native', 'preserve_operator', 'inductor_p800_tuned')])) == 2
    assert config.max_autotune_gemm_backends == baseline
    try:
        with patch.dict(os.environ, F06_RETEST_MODE='attention'), controls({}):
            raise ValueError('fixture')
    except ValueError:
        assert torch._native_multi_head_attention is native
        assert torch.nn.functional.scaled_dot_product_attention is original
    print(json.dumps(dict(version=f06.__version__, cpu=True, equal=5, graphs=parts, proof=record)))
