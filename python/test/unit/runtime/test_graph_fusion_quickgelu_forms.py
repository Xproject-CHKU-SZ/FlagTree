"""QuickGELU graph contracts, independent of device scheduling and model names."""
import copy
from unittest.mock import patch

import pytest
import torch
from torch import fx
from triton.experimental.graph_fusion import _model_inductor as model
from triton.experimental.graph_fusion import _template_local_fusion as regions
from triton.experimental.graph_fusion import _local_fusion as leaves


def _named(x):
    return torch.multiply(input=torch.sigmoid(input=torch.mul(input=x, other=1.702)), other=x)


def _methods(x):
    return x.multiply(other=x.mul(other=1.702).sigmoid())


def _aten(x):
    a = torch.ops.aten
    return a.mul.Tensor(self=x, other=a.sigmoid.default(self=a.mul.Scalar(self=x, other=1.702)))


def _reversed(x):
    return torch.sigmoid(1.702 * x) * x


def _plain(x):
    return x * torch.sigmoid(x * 1.702)


def _trace(fn, *args):
    gm = fx.symbolic_trace(fn)

    class Values(fx.Interpreter):
        def run_node(self, n):
            value = super().run_node(n)
            n.meta['example_value'] = value
            return value

    Values(gm).run(*args)
    return gm


@pytest.mark.parametrize("fn", [_named, _methods, _aten, _reversed, _plain])
@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize("layout", ["dense", "slice", "bias", "mixed"])
def test_product_and_template_keep_their_own_precision_contract(fn, dtype, layout):
    x = torch.linspace(-20, 20, 4 * 47).reshape(4, 47).to(dtype)
    if layout == 'slice':
        x = x.t().contiguous().t()
    if layout in ('mixed', 'bias'):
        b = torch.linspace(-2, 2, 47).to(torch.float32 if layout == 'mixed' else dtype)
        args = (x, b)
        gm = _trace(lambda a, bias: fn(a + bias), *args)
        x = x + b
    else:
        args = (x,)
        gm = _trace(fn, *args)
    original = gm.code
    optimized = copy.deepcopy(gm)
    assert [r['kind'] for r in model.expose_fp32_patterns(optimized)] == ['quick_gelu']
    expected = (x.float() * torch.sigmoid(x.float() * 1.702)).to(x.dtype)
    torch.testing.assert_close(optimized(*args), expected, rtol=0, atol=0)
    record = {}
    edited = regions.partition_regions(gm, ('quick_gelu',), lambda g, _: g, record)
    assert len(record['regions']) == 1
    assert gm.code == original
    torch.testing.assert_close(edited(*args), fn(x), rtol=0, atol=0)


@pytest.mark.parametrize("fn", [_named, _methods, _aten, _reversed, _plain])
def test_module_entry_uses_the_same_expression(fn):
    class Leaf(torch.nn.Module):
        def forward(self, x):
            return fn(x)
    assert leaves._quickgelu_graph(Leaf().eval()) is not None


@pytest.mark.parametrize('fn', [
    lambda x, y: x * torch.sigmoid(y * 1.702),
    lambda x, y: x * torch.sigmoid(x * 1.7),
    lambda x, y: x * torch.sigmoid(x * 1.702, out=y),
    lambda x, y: x * torch.sigmoid(torch.mul(x, 1.702, out=y)),
    lambda x, y: torch.mul(torch.sigmoid(x * 1.702), x, out=y),
    lambda x, y: torch.sigmoid(x.mul_(1.702)) * x,
    lambda x, y: x * (x * 1.702).sigmoid_(),
    lambda x, y: x * torch.sigmoid((x * 1.702).float()),
    lambda x, y: x * torch.sigmoid(x * y),
])
def test_mismatches_preserve_calls_and_outputs(fn):
    gm = _trace(fn, torch.ones(47), torch.ones(47))
    original = gm.code
    assert not model.expose_fp32_patterns(gm)
    assert not regions.discover_regions(gm, ('quick_gelu',))[0]
    assert gm.code == original


def test_live_scale_and_signal_are_not_promoted_or_dropped():
    def fn(x):
        scale = torch.multiply(input=x, other=1.702)
        signal = torch.sigmoid(input=scale)
        return x.mul(signal), signal, scale, signal
    x = torch.linspace(-3., 3., 151).half()
    gm = _trace(fn, x)
    assert not model.expose_fp32_patterns(gm)
    records = {}
    fused = regions.partition_regions(gm, ('quick_gelu',), lambda g, _: g, records)
    assert len(records['regions'][0]['outputs']) == 3
    result = fused(x)
    torch.testing.assert_close(result, fn(x), rtol=0, atol=0)
    assert result[1] is result[3]


def test_activation_only_has_a_real_candidate_and_checks_all_outputs():
    class Only(torch.nn.Module):
        def forward(self, x):
            return _named(x)
    x = torch.linspace(-10, 10, 65).half()
    record = {}
    with torch.no_grad(), patch.object(regions, '_p800_model', return_value=True), \
            patch.object(regions, '_supported_args', return_value=True), \
            patch.object(regions, 'compile_region', side_effect=lambda gm, args, *rest: gm.forward):
        routes = regions.template_local_candidate_routes(Only().eval(), prepare=lambda x: ((x,), {}),
                    validation_inputs=[((x,), {})], record=record, buffer_sizes=(512,))
        assert record['state'] == 'proposed'
        assert set(routes) == {'local_templates_quick_gelu_lm512'}
        result = routes['local_templates_quick_gelu_lm512'].call(x)
        torch.testing.assert_close(result, _named(x), rtol=0, atol=0)
