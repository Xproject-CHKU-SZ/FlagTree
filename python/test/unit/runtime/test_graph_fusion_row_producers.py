import operator
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_attention_layout, _p800_model_schedule
from triton.experimental.graph_fusion import _p800_row_producers as rows


def observed(fn, shapes):
    graph = fx.symbolic_trace(fn)
    mode = FakeTensorMode()
    class Populate(fx.Interpreter):
        def run_node(self, node):
            out = super().run_node(node)
            if isinstance(out, torch.Tensor):
                node.meta['val'] = FakeTensor(mode, out, torch.device('cuda:0'))
            return out
    Populate(graph).run(*(torch.empty(shape, device='meta') for shape in shapes))
    return graph


def soft(x):
    return torch.ops.flagtree_p800.model_short_softmax.default(x, -1, '')


@pytest.mark.parametrize('cols', [2, 19, 81, 256])
def test_private_chain_rewrites_with_dense_broadcast_and_neutral_tail(cols):
    shapes = [(2, 4, 3, cols), (2, 1, 3, cols)]
    def forward(x, mask):
        return soft(x * -0.375 + mask)
    gm = observed(forward, shapes)
    with patch.object(rows, '_on_p800', return_value=True):
        sites = rows.find_sites(gm.graph)
    assert len(sites) == 1
    rows.rewrite(gm, sites)
    assert not any(n.target in (operator.add, operator.mul) for n in gm.graph.nodes)
    assert any(n.target is torch.ops.flagtree_p800.scaled_add_row_softmax.default for n in gm.graph.nodes)
    x, mask = (torch.randn(s) for s in shapes)
    assert torch.equal(gm(x, mask), forward(x, mask))


@pytest.mark.parametrize('fn', [
    lambda x, m: (soft((scaled := x * 0.25) + m), scaled),
    lambda x, m: (soft(biased := x * 0.25 + m), biased),
    lambda x, m: soft(torch.add(x * 0.25, m, alpha=2)),
    lambda x, m: torch.nn.functional.scaled_dot_product_attention(x, x, x, attn_mask=m),
])
def test_shared_values_and_native_attention_stay_intact(fn):
    gm = observed(fn, [(2,3,7,7), (2,1,7,7)])
    with patch.object(rows, '_on_p800', return_value=True):
        assert not rows.find_sites(gm.graph)


@pytest.mark.parametrize('size,mask,expect', [
    ((2, 4, 7), (2, 1, 7), True), ((2, 4, 257), (257,), False),
    ((2, 4, 32), (2, 1, 1), False), ((2, 4, 32), (3,32), False),
    ((1, 7, 3, 19), (7,1,19), True),
])
def test_shape_cost_bound(size, mask, expect):
    assert rows._geometry(size, mask) is expect


def test_broadcast_row_addresses_general_axes():
    for shape, bias in [((2, 3, 4, 5, 7), (2, 1, 4, 1, 7)),
                        ((2, 3, 4, 7), (1, 3, 1, 7)), ((4, 7), (7,))]:
        import math
        ids = torch.arange(math.prod(bias[:-1])).reshape(bias[:-1])
        expected = torch.broadcast_to(ids, shape[:-1]).flatten().tolist()
        formula = rows._row_index(bias, shape).replace('/', '//')
        assert [eval(formula, {'__builtins__':{}}, {'row':i}) for i in range(len(expected))] == expected


def test_only_multiply_single_bias_boundary_is_eligible():
    def forward(x, mask):
        return (torch.ops.flagtree_p800.model_attention_probs.default(x, 0.125, mask, None, '', True),
                torch.ops.flagtree_p800.model_attention_probs.default(x, 8., mask, None, '', False),
                torch.ops.flagtree_p800.model_attention_probs.default(x, 0.125, mask, mask, '', True))
    graph = observed(forward, [(2,4,3,17), (2,1,3,17)])
    with patch.object(rows, '_on_p800', return_value=True):
        assert len(rows.find_sites(graph.graph)) == 1


def test_segment_can_keep_plain_or_choose_pool_without_forcing_attention():
    graph = fx.symbolic_trace(lambda x: x + 1.)
    baseline = lambda x: x + 1.
    audit = [{'row_producer_kinds': ['softmax', 'weighted_max']}]
    active = []
    def compiler(tolerance, key, kinds):
        active.append(kinds)
        def build(gm, args, log):
            wrong = kinds == ('softmax', 'weighted_max')
            return lambda x: x + (4. if wrong else 1.)
        return build
    def measure(functions, args, **kwargs):
        assert set(functions) == {'tuned','softmax','weighted_max'}
        return {k: [v, v] for k, v in {'tuned':4,'softmax':6,'weighted_max':2}.items()}
    with torch.no_grad(), patch.object(models, '_tuned_compiler', side_effect=compiler), \
            patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', side_effect=measure):
        call = models.guarded_row_backend(tolerance={'rtol':0,'atol':0}, environment_key='case',
                                          audit=audit, fallback=baseline)(graph, ())
        assert call(torch.tensor(3.)).item() == 4.
    assert active == [('softmax',), ('weighted_max',), ('softmax', 'weighted_max')]
    assert audit[-1]['route'] == 'weighted_max'
    assert audit[-1]['layout_changed']
    assert audit[-1]['rejected'][0]['route'] == 'softmax+weighted_max'


def test_no_eligible_site_uses_same_callable_without_new_compilation():
    graph = fx.symbolic_trace(lambda x: x)
    with patch.object(models, '_tuned_compiler', side_effect=AssertionError('unexpected compile')):
        baseline = graph.forward
        call = models.guarded_row_backend(tolerance={}, environment_key='empty', audit=[], fallback=baseline)(graph, ())
        assert call is baseline


@pytest.mark.parametrize('fn', [
    lambda x, m: torch.ops.flagtree_p800.model_attention_probs.default(x.transpose(-2,-1), 0.125, m, None, '', True),
    lambda x, m: torch.ops.flagtree_p800.model_attention_probs.default(x, 0.125, m.transpose(-2,-1), None, '', True),
    lambda x, m: torch.ops.flagtree_p800.model_attention_probs.default(x.half(), 0.125, m.half(), None, '', True),
    lambda x, m: torch.ops.flagtree_p800.model_attention_probs.default(x, float('nan'), m, None, '', True),
])
def test_ineligible_geometry_precision_or_scale_preserves_original(fn):
    graph = observed(fn, [(2,3,7,7), (2,1,7,7)])
    with patch.object(rows, '_on_p800', return_value=True):
        assert rows.find_sites(graph.graph) == []


def test_inexact_layout_at_lowering_stays_on_original_route():
    from unittest.mock import MagicMock
    x, mask = MagicMock(), MagicMock()
    for tensor,shape in [(x,(2,3,7,7)),(mask,(2,1,7,7))]:
        tensor.get_size.return_value=shape
        tensor.get_dtype.return_value=torch.float32
        tensor.get_device.return_value=torch.device('cuda:0')
    original=MagicMock(spec=rows.ir.TensorBox)
    storage=MagicMock()
    storage.get_layout.return_value.is_contiguous.return_value=False
    with patch.object(rows, '_on_p800', return_value=True), patch.object(rows, 'toolchain_available',return_value=True), \
         patch.object(rows.ir.ExternKernel, 'realize_input', return_value=storage), \
         patch.object(_p800_attention_layout, '_lower_probs', return_value=original) as baseline, \
         patch.object(rows,'_template',side_effect=AssertionError('would copy external fixed layout')):
        assert rows._lower(x,0.125,mask,'current') is original
    baseline.assert_called_once_with(x,0.125,mask,multiply=True)


@pytest.mark.parametrize('mode', ['named_dim', 'named_revision'])
def test_short_softmax_keyword_arguments(mode):
    def forward(x, mask):
        op = torch.ops.flagtree_p800.model_short_softmax.default
        add = x * 0.25 + mask
        return op(add, dim=-1) if mode == 'named_dim' else op(add, -1, revision='test')

    gm = observed(forward, [(4, 65), (65,)])
    with patch.object(rows, '_on_p800', return_value=True):
        sites = rows.find_sites(gm.graph)
    assert len(sites) == 1
    rows.rewrite(gm, sites)
    node, = [n for n in gm.graph.nodes if n.op == 'call_function']
    assert node.target == torch.ops.flagtree_p800.scaled_add_row_softmax.default and not node.kwargs


@pytest.mark.parametrize('chain', [
    lambda x, b: torch.add(input=torch.mul(input=x, other=-0.375), other=b, alpha=1),
    lambda x, b: torch.ops.aten.add.Tensor(self=torch.ops.aten.mul.Scalar(self=x, other=-0.375), other=b),
    lambda x, b: x.multiply(-0.375).add(b),
    lambda x, b: torch.multiply(-0.375, x) + b,
])
def test_row_inputs_bind_before_private_chain_checks(chain):
    shapes = [(2, 4, 3, 19), (2, 1, 3, 19)]
    gm = observed(lambda x, b: soft(chain(x, b)), shapes)
    with patch.object(rows, '_on_p800', return_value=True):
        sites = rows.find_sites(gm.graph)
    assert len(sites) == 1
    rows.rewrite(gm, sites)
    x, b = (torch.randn(s) for s in shapes)
    assert torch.equal(gm(x, b), soft(chain(x, b)))


def test_empty_batches_never_reach_the_raw_row_launcher():
    shape, bias = (2, 0, 19), (1, 19)
    assert rows._geometry(shape, bias)
    assert not rows._geometry((1, 19), (0, 19))
    assert not rows._geometry((2, 0), (0,))
    assert not rows._geometry((0, 257), (257,))
    with pytest.raises(ValueError, match="Invalid row geometry"):
        rows.raw_handle(shape, bias, 0.25)
