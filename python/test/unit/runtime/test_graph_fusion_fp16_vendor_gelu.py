"""P800 FP16 exact-GELU coverage in the normal inference search."""
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion import _p800_model_layernorm as lowering
from triton.experimental.graph_fusion._whole_model_selection import select_p800_inference_paths


def graph_for(target, *, kw=None, mode=None, out=False, dtype=torch.float16,
              stride=(5, 1), requires_grad=False, device='cuda:0'):
    graph = fx.Graph()
    x = graph.placeholder('x')
    example = torch.empty_strided((3, 5), stride, dtype=dtype, requires_grad=requires_grad, device='meta')
    x.meta['val'] = FakeTensor(FakeTensorMode(), example, torch.device(device))
    kwargs = {} if mode is None else {'approximate': mode}
    if kw:
        kwargs[kw] = x
    if out:
        kwargs['out'] = graph.placeholder('out')
    graph.output(graph.call_function(target, () if kw else (x,), kwargs))
    return fx.GraphModule({}, graph)


@pytest.mark.parametrize(('target', 'kw'), [
    (torch.nn.functional.gelu, None), (torch.nn.functional.gelu, 'input'),
    (torch.ops.aten.gelu.default, None), (torch.ops.aten.gelu.default, 'self'),
    (torch.ops.aten.gelu, None), (torch.ops.aten.gelu, 'self'),
])
def test_matching_exact_half_sites_rewrites_to_one_equivalent_vendor_call(target, kw):
    gm = graph_for(target, kw=kw, mode='none')
    # Infinity and NaN handling are part of the original exact activation.
    x = torch.linspace(-6., 6., 15, dtype=torch.float16).reshape(3, 5)
    x[0, :3] = torch.tensor([float('-inf'), float('inf'), float('nan')], dtype=x.dtype)
    expected = gm(x)
    old_code = gm.code
    with patch.object(lowering, '_on_p800', return_value=True):
        assert len(models._fp16_gelu_regions(gm)) == 1 and gm.code == old_code
        assert lowering.preserve_vendor_gelu(gm, fp16_exact=True) == 1
    node, = (n for n in gm.graph.nodes if n.op == 'call_function')
    assert node.target == torch.ops.flagtree_p800.vendor_gelu.default
    actual = gm(x)
    assert actual.shape == expected.shape and actual.stride() == expected.stride()
    torch.testing.assert_close(actual, expected, atol=0, rtol=0, equal_nan=True)


@pytest.mark.parametrize('target,kwargs', [
    (torch.ops.aten.gelu, {'mode': 'tanh'}), (torch.ops.aten.gelu, {'out': True}),
    (torch.ops.aten.gelu.out, {'out': True}), (torch.nn.functional.gelu, {'dtype': torch.bfloat16}),
    (torch.nn.functional.gelu, {'dtype': torch.float32}), (torch.nn.functional.gelu, {'requires_grad': True}),
    (torch.nn.functional.gelu, {'device': 'cpu'}), (torch.nn.functional.gelu, {'device': 'cuda:1'}),
    (torch.nn.functional.gelu, {'stride': (1, 3)}), (torch.nn.functional.gelu, {'stride': (7, 1)}),
])
def test_out_other_contracts_and_input_layouts_keep_their_native_route(target, kwargs):
    gm = graph_for(target, **kwargs)
    old_code = gm.code
    with torch.enable_grad(), patch.object(lowering, '_on_p800', side_effect=lambda d: d.index == 0):
        assert not models._fp16_gelu_regions(gm)
        assert not lowering.preserve_vendor_gelu(gm, fp16_exact=True)
    assert gm.code == old_code
    if 'stride' in kwargs:
        x = torch.empty_strided((3, 5), kwargs['stride'], dtype=torch.float16).normal_()
        assert gm(x).stride() == target(x).stride()


def test_half_gelu_proposed_even_without_islands_and_has_to_pass_public_outputs():
    native, vendor = 'inductor_native', models.FP16_GELU_ROUTE
    calls = []
    def prepare(route):
        calls.append(route)
        if route == native:
            exc = AssertionError('native public output differs')
            exc.f06_precision_proposals = (vendor,)
            raise exc
        return lambda x: (x, x), (), True
    def validate(out):
        assert out == (7, 7)
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', return_value=[1.]):
        winner, route = select_p800_inference_paths(prepare, 7, validate, {}, dtype='float16')
        assert route == vendor and winner(7) == (7, 7)
    assert calls == [native, vendor]


def test_full_output_gate_keeps_native_when_only_vendor_second_leaf_is_wrong():
    native, vendor = 'inductor_native', models.FP16_GELU_ROUTE
    def prepare(route):
        if route == native:
            return lambda x: (x, x), {vendor}, False
        return lambda x: (x, x + 1), set(), True
    def validate(out):
        assert out == (7, 7)
    record = {}
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', return_value=[1.]):
        winner, route = select_p800_inference_paths(prepare, 7, validate, record, dtype='float16')
        assert route == native and winner(7) == (7, 7)
    assert set(record['preparation']) == {native, vendor}


def test_discovery_keeps_native_and_rewrites_only_the_separate_candidate():
    gm = graph_for(torch.ops.aten.gelu)
    sample = next(n for n in gm.graph.nodes if n.op == 'placeholder').meta['val']
    def compile_fx(captured, examples, **_options):
        return next(n.target for n in captured.graph.nodes if n.op == 'call_function')
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
            patch.object(lowering, '_on_p800', return_value=True), \
            patch('torch._inductor.compile_fx.compile_fx', side_effect=compile_fx):
        audit = []
        native = models.native_inductor_backend(audit=audit, environment_key='test', discover_fp16_islands=True)
        assert native(gm, [sample]) == torch.ops.aten.gelu
        assert audit[0]['route'] == 'inductor_native'
        assert audit[0]['precision_proposals'] == [models.FP16_GELU_ROUTE]
        vendor = models.native_inductor_backend(audit=audit, environment_key='test', vendor_fp16_gelu=True)
        assert vendor(gm, [sample]) == torch.ops.flagtree_p800.vendor_gelu.default
        assert audit[1]['route'] == models.FP16_GELU_ROUTE
        assert len(audit[1]['regions']) == 1
        assert next(n.target for n in gm.graph.nodes if n.op == 'call_function') == torch.ops.aten.gelu


@pytest.mark.parametrize('kind', ['mutates_input', 'rng', 'module', 'ambient_autocast', 'captured_autocast'])
def test_calibration_rejects_effectful_graphs_and_unverified_autocast_dispatch(kind):
    gm = graph_for(torch.ops.aten.gelu.default)
    gelu = next(n for n in gm.graph.nodes if n.op == 'call_function')
    x, = gelu.args
    with gm.graph.inserting_before(gelu):
        if kind == 'mutates_input':
            gm.graph.call_method('add_', (x, 1))
        elif kind == 'rng':
            gm.graph.call_function(torch.rand_like, (x,))
        elif kind == 'module':
            gm.add_submodule('opaque', torch.nn.Identity())
            gm.graph.call_module('opaque', (x,))
        elif kind == 'captured_autocast':
            from torch.amp.autocast_mode import _enter_autocast, _exit_autocast
            context = gm.graph.call_function(_enter_autocast, ('cuda', torch.float16, True, False))
            with gm.graph.inserting_after(gelu):
                gm.graph.call_function(_exit_autocast, (context,))
    gm.recompile()
    with patch.object(lowering, '_on_p800', return_value=True), \
            patch.object(torch, 'is_autocast_enabled', return_value=kind == 'ambient_autocast'):
        assert not models._fp16_gelu_regions(gm)


@pytest.mark.parametrize('functional', [True, False])
@pytest.mark.parametrize('training', [True, False])
def test_running_statistics_are_only_replayable_in_evaluation(functional, training):
    from triton.experimental.graph_fusion._p800_guard_combinations import has_implicit_replay_effect
    graph = fx.Graph()
    x, mean, var = [graph.placeholder(name) for name in ('x', 'mean', 'var')]
    if functional:
        y = graph.call_function(torch.nn.functional.batch_norm, (x, mean, var), {'training': training})
    else:
        y = graph.call_function(torch.batch_norm, (x, None, None, mean, var, training, .1, 1e-5, False))
    graph.output(y)
    gm = fx.GraphModule({}, graph)
    avg = torch.zeros(3)
    gm(torch.ones((4, 3)), avg, torch.ones_like(avg))
    assert bool(avg.count_nonzero()) == training
    assert has_implicit_replay_effect(graph) == training
    assert models._fp16_replay_safe(graph) != training


@pytest.mark.parametrize('with_samples', [False, True])
def test_fractional_pool_without_explicit_samples_advances_rng(with_samples):
    from triton.experimental.graph_fusion._p800_guard_combinations import has_implicit_replay_effect
    graph = fx.Graph()
    x = graph.placeholder('x')
    kw = {'output_size': (2, 2)}
    if with_samples:
        kw['_random_samples'] = graph.placeholder('samples')
    graph.output(graph.call_function(torch.nn.functional.fractional_max_pool2d, (x, 2), kw))
    gm = fx.GraphModule({}, graph)
    samples = (torch.zeros((1, 1, 2)),) if with_samples else ()
    with torch.random.fork_rng(devices=[]):
        before = torch.get_rng_state().clone()
        gm(torch.ones((1, 1, 5, 5)), *samples)
        assert torch.equal(before, torch.get_rng_state()) == with_samples
    assert has_implicit_replay_effect(graph) != with_samples


def test_positional_inplace_and_stochastic_activation_are_not_replayed():
    from triton.experimental.graph_fusion._p800_guard_combinations import has_implicit_replay_effect
    for target, args, expected in [
            (torch.nn.functional.rrelu, (.1, .3, True, False), True),
            (torch.nn.functional.rrelu, (.1, .3, False, True), True),
            (torch.nn.functional.rrelu, (.1, .3, False, False), False),
            (torch.nn.functional.relu, (True,), True), (torch.nn.functional.relu, (False,), False)]:
        graph = fx.Graph()
        x = graph.placeholder('x')
        graph.output(graph.call_function(target, (x, *args)))
        assert has_implicit_replay_effect(graph) == expected


def test_norm_without_gelu_is_a_distinct_fp16_public_candidate():
    gm = graph_for(torch.nn.functional.layer_norm, kw=None)
    node = next(n for n in gm.graph.nodes if n.op == 'call_function')
    node.args = (node.args[0], (5,))
    gm.recompile()
    sample = next(iter(gm.graph.nodes)).meta['val']
    audit = []
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
         patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda g, xs, **kw: g):
        baseline = models.native_inductor_backend(audit=audit, environment_key='test',
                                                 discover_fp16_islands=True)(gm, [sample])
        vendor = models.native_inductor_backend(audit=audit, environment_key='test', vendor_fp16_norm=True)(gm, [sample])
    assert models.FP16_NORM_ROUTE in audit[0]['precision_proposals']
    assert models.FP16_GELU_ROUTE not in audit[0]['precision_proposals']
    assert audit[1]['route'] == models.FP16_NORM_ROUTE
    assert next(n for n in gm.graph.nodes if n.op == 'call_function').target == torch.nn.functional.layer_norm
    assert next(n for n in vendor.graph.nodes if n.op == 'call_function').target == torch.ops.flagtree_p800.vendor_layernorm.default
    x = torch.linspace(-2., 3., 15, dtype=torch.float16).reshape(3, 5)
    torch.testing.assert_close(vendor(x), baseline(x), atol=0, rtol=0)


def test_engine_candidate_wraps_only_its_own_inference_compiler():
    gm = graph_for(torch.mm)
    matrix = next(n for n in gm.graph.nodes if n.op == 'call_function')
    with gm.graph.inserting_before(matrix):
        weight = gm.graph.placeholder('weight')
    sample = next(iter(gm.graph.nodes)).meta['val']
    weight.meta['val'] = sample.T
    matrix.args = (matrix.args[0], weight)
    gm.recompile()
    audit = []
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
         patch('torch._inductor.compile_fx.compile_fx', side_effect=lambda g, xs, **kw: kw):
        base = models.native_inductor_backend(audit=audit, environment_key='test',
                                              discover_fp16_islands=True)(gm, [sample, weight.meta['val']])
        with patch('triton.experimental.graph_fusion._engine_runtime.compile_plans', return_value='plans') as plans:
            variant = models.native_inductor_backend(audit=audit, environment_key='test', engine_schedule=True)(
                gm, [sample, weight.meta['val']])
            assert variant['inner_compile'](gm, [sample, weight.meta['val']], is_inference=True) == 'plans'
    assert 'inner_compile' not in base
    assert models.FP16_ENGINE_ROUTE in audit[0]['precision_proposals']
    assert audit[1]['route'] == models.FP16_ENGINE_ROUTE
    assert plans.call_args.args[-1] is audit[1]
    assert plans.call_args.kwargs == {'fuse_graph': False}
