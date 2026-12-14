"""M58 x M60 menus, actual dispatch flags, guards and cache isolation."""
from unittest.mock import patch

import pytest
import torch
from torch import fx
from torch._subclasses.fake_tensor import FakeTensor, FakeTensorMode
from triton.experimental.graph_fusion import _model_inductor as m
from triton.experimental.graph_fusion import _whole_model_selection as selectors


def graph_with_residual(rows, dtype=torch.half, write=False, with_norm=True):
    g = fx.Graph()
    mode = FakeTensorMode()

    def value(n, shape):
        n.meta['val'] = FakeTensor(mode, torch.empty(shape, dtype=dtype, device='meta'), torch.device('cuda:0'))
        return n

    x = value(g.placeholder('x'), (rows, 256))
    w = value(g.placeholder('weight'), (256, 256))
    if write:
        g.call_method('zero_', (x,))
    a = value(g.call_function(torch.nn.functional.linear, (x, w)), (rows, 256))
    y = value(g.call_function(torch.add, (a, x)), (rows, 256))
    g.output(g.call_function(torch.nn.functional.layer_norm, (y, (256,))) if with_norm else y)
    return fx.GraphModule({}, g), [x.meta['val'], w.meta['val']]


@pytest.mark.parametrize('rows,dtype,write,device,expected', [
    (256, torch.half, False, True, True), (257, torch.half, False, True, True),
    (255, torch.half, False, True, False), (257, torch.float, False, True, False),
    (257, torch.bfloat16, False, True, False),
    (257, torch.half, True, True, False), (257, torch.half, False, False, False)])
def test_tile_invitation(rows, dtype, write, device, expected):
    gm, _ = graph_with_residual(rows, dtype, write)
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=device):
        assert bool(m._fp16_lm_regions(gm)) == expected


def test_full_factorial_preserves_stock_graph_and_appends_matching_options():
    gm, examples = graph_with_residual(257)
    before = gm.code
    audit = []
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
         patch.object(m, '_fp16_linear_regions', return_value=[dict(kind='vendor_fp16_linear')]), \
         patch.object(m, '_fp16_norm_regions', return_value=[dict(kind='vendor_fp16_layernorm')]), \
         patch.object(m, '_fp16_softmax_regions', return_value=[dict(kind='vendor_fp16_softmax')]), \
         patch.object(m, 'compile_native_inductor', side_effect=lambda *a, **kw: kw):
        native = m.native_inductor_backend(audit=audit, environment_key='test', discover_fp16_islands=True)(gm, examples)
        assert 'fp16_lm_audit' not in native and not native.get('vendor_fp16_linear') and not native.get('vendor_fp16_norm')
        assert set(m.FP16_SCHEDULE_ROUTES) <= set(audit[0]['precision_proposals'])
        assert len(m.FP16_SCHEDULE_ROUTES) == 6
        for k, options in m.FP16_SCHEDULE_ROUTES.items():
            kw = m.native_inductor_backend(audit=audit, environment_key='test', **options)(gm, examples)
            assert audit[-1]['route'] == k
            expected = dict(options)
            if expected.get('vendor_fp16_softmax'):
                expected['vendor_fp16_norm'] = True
            for label in ('vendor_fp16_linear', 'vendor_fp16_norm', 'vendor_fp16_softmax'):
                assert kw.get(label, False) == expected.get(label, False)
            assert ('fp16_lm_audit' in kw) == options.get('fp16_lm', False)
            record = dict(rejected=[], candidate_regions={})
            direct = {}
            m._append_fp16_norm_and_schedule(direct, gm, examples, record, {k})
            assert list(direct) == [k] and not record['rejected']
            for label in ('vendor_fp16_linear', 'vendor_fp16_norm', 'vendor_fp16_softmax'):
                assert direct[k].get(label, False) == expected.get(label, False)
            assert ('fp16_lm_audit' in direct[k]) == ('fp16_lm_audit' in kw)
        assert before == gm.code


def test_missing_component_does_not_create_an_alias():
    assert not m._fp16_combinations([], [], [])
    assert not m._fp16_combinations([1], [], [])
    assert m._fp16_combinations([1], [1], []) == [m.FP16_LINEAR_NORM_ROUTE]
    assert set(m._fp16_combinations([], [1], [1])) == {m.FP16_LM_ROUTE, m.FP16_NORM_ROUTE + '_lm'}
    assert set(m._fp16_combinations([], [], [1], [1])) == {m.FP16_LM_ROUTE, m.FP16_SOFTMAX_ROUTE + '_lm'}
    assert not m._fp16_combinations([], [], [], [1])


@pytest.mark.parametrize('norm,softmax,lm,expected', [
    (True, True, True, m.FP16_SOFTMAX_ROUTE + '_lm'), (False, True, True, m.FP16_SOFTMAX_ROUTE + '_lm'),
    (True, True, False, m.FP16_SOFTMAX_ROUTE), (True, False, True, m.FP16_NORM_ROUTE + '_lm'),
    (True, False, False, m.FP16_NORM_ROUTE), (False, False, True, m.FP16_LM_ROUTE),
])
def test_softmax_combination_only_attributes_active_tower_sites(norm, softmax, lm, expected):
    gm, examples = graph_with_residual(257)
    audit = []
    with patch('triton.experimental.graph_fusion._p800_inductor_gelu._on_p800', return_value=True), \
         patch.object(m, '_fp16_norm_regions', return_value=['norm'] if norm else []), \
         patch.object(m, '_fp16_softmax_regions', return_value=['softmax'] if softmax else []), \
         patch.object(m, '_fp16_lm_regions', return_value=['lm'] if lm else []), \
         patch.object(m, 'compile_native_inductor', side_effect=lambda *a, **kw: kw):
        kw = m.native_inductor_backend(audit=audit, environment_key='test', fp16_lm=True,
                                        vendor_fp16_softmax=True)(gm, examples)
    assert audit[-1]['route'] == expected
    assert kw.get('vendor_fp16_norm', False) is norm
    assert kw.get('vendor_fp16_softmax', False) is softmax
    assert ('fp16_lm_audit' in kw) is lm


def test_scoped_schedule_is_restored_on_compile_error():
    from torch._inductor import config
    from torch._inductor.codegen.triton import TritonKernel
    gm, examples = graph_with_residual(257)
    old = (TritonKernel.codegen_body, config.fx_graph_cache)
    def fail(*args, **kwargs):
        assert TritonKernel.codegen_body is not old[0] and not config.fx_graph_cache
        raise RuntimeError('test compile failure')
    with patch('torch._inductor.compile_fx.compile_fx', side_effect=fail):
        with pytest.raises(RuntimeError, match='test compile failure'):
            m.compile_native_inductor(gm, examples, on_p800=True, fp16_lm_audit=[])
    assert (TritonKernel.codegen_body, config.fx_graph_cache) == old


def test_native_survives_unsupported_schedule_and_bad_secondary_output():
    seen = []
    def prepare(name):
        seen.append(name)
        if name == m.FP16_LM_ROUTE:
            raise ValueError('unsupported lowering')
        if name == 'inductor_native':
            return lambda x: (x, x), set(m.FP16_SCHEDULE_ROUTES), True
        return lambda x: (x, x+1), set(), True
    def validate(pair):
        assert pair == (7, 7)
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', return_value=[1.]):
        fn, route = selectors.select_p800_inference_paths(prepare, 7, validate, {}, dtype='float16')
    assert seen[0] == route == 'inductor_native' and fn(7) == (7, 7)
    assert set(seen[1:]) == set(m.FP16_SCHEDULE_ROUTES)


@pytest.mark.parametrize("extent,reduce,second,expected", [
    (65535, 1, torch.float16, False),
    (65536, 1, torch.float16, True),
    (65537, 1, torch.float16, True),
    (70000, 1, torch.int64, False),
    (70000, 1, torch.bool, False),
    (70000, 1, torch.float32, False),
    (70000, 128, torch.float16, False),
    (None, 1, torch.float16, False),
])
def test_scheduler_retains_native_configs_and_guards_final_buffers(extent, reduce, second, expected):
    import sympy
    from types import SimpleNamespace
    from torch._inductor.virtualized import V
    from triton.experimental.graph_fusion._p800_model_schedule import p800_lm_schedule
    graph = SimpleNamespace(
        sizevars=SimpleNamespace(size_hint=lambda n, fallback: int(n)),
        get_dtype={'src': torch.float16, 'out': second}.__getitem__,
    )
    features = SimpleNamespace(
        numel=sympy.Symbol('n', positive=True) if extent is None else sympy.Integer(extent),
        reduction_numel=sympy.Integer(reduce), buf_accesses=lambda: ('src', 'out'),
    )
    native = SimpleNamespace(triton_kernel_kwargs=lambda cls, f, groups, kw: kw)
    with V.set_graph_handler(graph), V.set_choices_handler(native):
        with p800_lm_schedule(buffer_bytes=1024, fp16_pointwise_only=True):
            kwargs = V.choices.triton_kernel_kwargs(None, features, [], {})
            assert ('fixed_config' in kwargs) == expected
            if expected:
                assert kwargs['fixed_config']['XBLOCK'] == 32768
            prior = {'fixed_config': object()}
            assert V.choices.triton_kernel_kwargs(None, features, [], prior) is prior
        assert V.choices is native
