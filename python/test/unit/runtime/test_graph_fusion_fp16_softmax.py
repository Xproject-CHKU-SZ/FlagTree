"""Semantic boundaries and default candidate admission for half softmax."""
from unittest.mock import patch
import pytest
import torch
from torch import fx
from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_fp16_softmax as soft
from triton.experimental.graph_fusion._whole_model_selection import select_p800_inference_paths


def graph(target=torch.softmax, input_dtype=torch.float16, dim=-1, **kw):
    g = fx.Graph(); x = g.placeholder('x')
    x.meta['val'] = torch.empty((3, 11), dtype=input_dtype, device='meta')
    n = g.call_function(target, (x, dim), kw); g.output(n)
    return fx.GraphModule({}, g)


@pytest.mark.parametrize('width', [1, 7, 41, 227, 257])
@pytest.mark.parametrize('hole', [False, True])
def test_boundary_preserves_strides_masks_special_values_and_original_rounding(width, hole):
    gm = graph()
    x = torch.randn((3, width * 2 if hole else width), dtype=torch.float16)
    if hole: x = x[:, ::2]
    x[0, ::3] = -float('inf')
    x[1, -1] = float('nan')
    expected = gm(x)
    assert len(soft.preserve(gm)) == 1
    actual = gm(x)
    assert actual.dtype == expected.dtype and actual.stride() == expected.stride()
    torch.testing.assert_close(actual, expected, atol=0, rtol=0, equal_nan=True)


@pytest.mark.parametrize('dtype,kwargs', [(torch.float32, {}), (torch.bfloat16, {}),
    (torch.float16, {'dtype': torch.float32}), (torch.float16, {'out': None})])
def test_other_contracts_are_not_rewritten(dtype, kwargs):
    gm = graph(input_dtype=dtype, **kwargs); old = gm.code
    assert soft.preserve(gm) == [] and gm.code == old


def test_candidate_must_pass_every_output_and_keeps_native_available():
    route = models.FP16_SOFTMAX_ROUTE
    def prepare(name):
        if name == 'inductor_native': return lambda x: (x, x), {route}, False
        return lambda x: (x, x+1), set(), True
    def validate(out): assert out == (7, 7)
    record = {}
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', return_value=[1.]):
        chosen, name = select_p800_inference_paths(prepare, 7, validate, record, dtype='float16')
    assert name == 'inductor_native' and chosen(7) == (7, 7)
    assert set(record['preparation']) == {'inductor_native', route}
