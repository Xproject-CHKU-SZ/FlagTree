"""Precision, fallback, and whole-adapter admission for the FP16 candidate family."""
from unittest.mock import patch

import pytest
import torch
from torch import fx

from triton.experimental.graph_fusion import _model_inductor as models
from triton.experimental.graph_fusion._whole_model_selection import select_p800_inference_paths

ROUTE = models.FP16_ISLAND_ROUTE
NATIVE = 'inductor_native'
EXACT = dict(atol=0., rtol=0.)


@pytest.mark.parametrize('comparison', ['__eq__', '__ne__', '__lt__', '__le__', '__gt__', '__ge__'])
def test_tensor_rich_comparison_returns_fresh_mask(comparison):
    graph = fx.Graph()
    x = graph.placeholder('tokens')
    view = graph.call_method('view', (x, -1))
    view.meta['example_value'] = torch.arange(4)
    mask = graph.call_method(comparison, (view, 2))
    graph.output(graph.call_method('fill_', (mask, True)))
    assert models._fp16_replay_safe(graph)


@pytest.mark.parametrize('write', ['eq_', '__iadd__', '__setitem__', 'out', 'unknown'])
def test_real_tensor_writes_and_unknown_receivers_keep_the_replay_guard(write):
    graph = fx.Graph()
    x = graph.placeholder('tokens')
    target = graph.call_method('view', (x, -1))
    if write == 'unknown':
        result = graph.call_method('__eq__', (target, 3))
    else:
        target.meta['example_value'] = torch.arange(4)
        if write == 'out':
            result = graph.call_function(torch.eq, (x, 2), {'out':target})
        else:
            args = (target, 0, 1) if write == '__setitem__' else (target, 1)
            result = graph.call_method(write, args)
    graph.output(result)
    assert models._calibration_writes(graph, recognize_functional_allocations=True) == ([0], [])
    assert not models._fp16_replay_safe(graph)


def test_rejected_island_never_enters_existing_selector_timing_pool():
    x = torch.arange(8, dtype=torch.float16)
    graph = fx.symbolic_trace(lambda a: (a + 1,))
    record = dict(candidate_regions={NATIVE: []}, rejected=[])
    candidates = {NATIVE: graph}
    # Same numbers with the wrong public dtype must fail the FP16 guard.
    with patch.object(models, '_compile_fp16_island_graph',
                      return_value=(lambda a: [(a + 1).float()], [{'nodes': ['add']}])):
        models._append_fp16_island(candidates, graph, [x], EXACT, record)
    timed = []
    def measure(routes, args, **kwargs):
        timed.extend(routes)
        return {name: [1.] for name in routes}
    with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end', measure):
        result = models._SelectGraph(candidates, models._fp32_reference(graph), EXACT, record)(x)
    assert torch.equal(result[0], x + 1)
    assert record['route'] == NATIVE and timed == [NATIVE]
    assert record['rejected'][0]['route'] == ROUTE


def test_dynamic_guard_rechecks_geometry_and_selects_only_a_validated_native():
    x = torch.arange(8, dtype=torch.float16)
    graph = fx.symbolic_trace(lambda a: (a + 1,))
    record = dict(candidate_regions={ROUTE: [{}], NATIVE: []}, rejected=[])
    def candidate(a):
        return [a + (1 if a.numel() == 8 else 2)]
    with patch('triton.experimental.graph_fusion._p800_attention_route._symbolic_inputs',
               return_value=[(0, 'size', 0)]), torch.no_grad():
        call = models._fp16_guard_decisions(graph, {ROUTE: candidate, NATIVE: graph}, record, EXACT, compare_native=False)
        for a in (x, x[:2], x[:2], x):
            torch.testing.assert_close(call(a)[0], a + 1, rtol=0, atol=0)
    assert [guard['route'] for guard in record['precision_guards']] == [ROUTE, NATIVE]


@pytest.mark.parametrize('match,accurate', [(False, False), (True, False), (True, True)])
def test_whole_model_fp16_compares_only_changed_validated_outputs(match, accurate):
    called = []
    def native(x): return (x + 1, x - 1)
    def alternative(x): return (x + 1, x - (1 if accurate else 3))
    def prepare(name):
        called.append(name)
        if name == NATIVE:
            return native, {ROUTE} if match else set(), False
        assert name == ROUTE
        return alternative, set(), True
    def validate(out):
        assert out == (4, 2)
    def measure(fn, args, count):
        return [2. if fn is native else 1.] * count
    record = {}
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', measure):
        selected, winner = select_p800_inference_paths(prepare, 3, validate, record, dtype='float16')
    assert called == ([NATIVE, ROUTE] if match else [NATIVE])
    assert winner == (ROUTE if accurate else NATIVE) and selected(3) == (4, 2)
    if not match:
        assert record['timing_skipped'] == 'single_valid_path'


@pytest.mark.parametrize('kind', ['fp32_input', 'integer_with_half_buffer'])
def test_discovery_uses_actual_rounding_edge_even_without_half_inputs(kind):
    from torch.fx.experimental.proxy_tensor import make_fx

    class Model(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer('offset', torch.ones(4, dtype=torch.float16))
        def forward(self, x):
            v = x.float() if kind == 'fp32_input' else x + self.offset.float()
            return ((v + 1.).half().float() - 2.)

    x = torch.arange(4, dtype=torch.float32 if kind == 'fp32_input' else torch.int64)
    graph = make_fx(Model())(x)
    assert models._fp16_island_sites(graph, (x,))
    untouched = make_fx(lambda a: a.float() + 1)(x)
    assert not models._fp16_island_sites(untouched, (x,))


def test_source_reference_separates_fp32_calculation_from_public_storage():
    class WithOutput(torch.nn.Module):
        def forward(self, x):
            rounded = (x.float() + 1).half()
            return rounded, rounded.view(-1), torch.relu(rounded)

    x = torch.full((2, 2), 2048, dtype=torch.float16)
    ref = models._fp32_reference(fx.symbolic_trace(WithOutput()))
    y, view, math = ref(x)
    assert y.dtype == view.dtype == torch.float32 and (y == 2049).all()
    assert math.dtype == torch.float32 and (math == 2049).all()
    assert all(t.dtype == torch.float16 for t in ref._f06_storage_reference(x))
    assert ref._f06_output_storage == {0: torch.float16, 1: torch.float16}


@pytest.mark.parametrize('form', ['half', 'to', 'aten'])
def test_public_compile_model_with_declared_fp16_output_on_cpu(form):
    from triton.experimental.graph_fusion import compile_model

    class Model(torch.nn.Module):
        def forward(self, x):
            acc = (x.float() + 1.).half().float() - 2048.
            if form == 'half':
                return acc.half()
            if form == 'to':
                return acc.to(dtype=torch.float16)
            return torch.ops.aten._to_copy.default(acc, dtype=torch.float16)

    x = torch.full((2, 8), 2048, dtype=torch.float16)
    model = Model().eval()
    log = []
    # CPU kernels are synchronous; the P800 benchmark timer calls this hook.
    # Dynamo, native Inductor, candidate compilation, and validation all run.
    with torch.no_grad(), patch.object(torch.cuda, 'synchronize', lambda: None):
        run = compile_model(model, tolerance=EXACT, audit=log, fullgraph=True, vendor_capture=False)
        result = run(x)
        assert model(x).count_nonzero().item() == 0
        torch.testing.assert_close(result, torch.ones_like(x), rtol=0, atol=0)
    assert any(row.get('state') == 'selected' and row.get('reference_output_storage') for row in log)


def test_no_candidate_passing_fp32_cannot_be_an_original_fallback():
    x = torch.tensor([2048.], dtype=torch.float16)
    graph = fx.symbolic_trace(lambda a: (((a.float() + 1).half().float() - 2048).half(),))
    record = dict(candidate_regions={NATIVE: []}, rejected=[])
    call = models._fp16_guard_decisions(graph, {NATIVE: graph}, record, EXACT, compare_native=False)
    with torch.no_grad(), pytest.raises(RuntimeError, match='No whole-graph candidate passed FP32'):
        call(x)
    assert record['state'] == 'rejected' and record['route'] is None
    assert record['rejected'][0]['route'] == NATIVE


def test_fp32_oracle_reads_live_bound_values_without_changing_weights():
    class WithWeights(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer('weight', torch.tensor([1.], dtype=torch.float16))
        def forward(self, x):
            return (x + self.weight).half()

    gm = fx.symbolic_trace(WithWeights())
    x = torch.tensor([2048.], dtype=torch.float16)
    ref = models._fp32_reference(gm, (x,))
    assert ref(x).item() == 2049.
    gm.weight.fill_(3.)
    assert ref(x).item() == 2051.
    assert gm.weight.dtype == torch.float16
    assert ref._f06_storage_reference(x).item() == 2052.


def test_unhandled_opaque_roundtrip_cannot_be_a_passing_fp32_reference():
    def hidden_cast(x):
        return x.half().float()
    graph = fx.Graph()
    x = graph.placeholder('x')
    graph.output(graph.call_function(hidden_cast, (x,)))
    gm = fx.GraphModule({}, graph)
    sample = torch.tensor([2049.], dtype=torch.float32)
    ref = models._fp32_reference(gm, check_storage=True)
    with pytest.raises(ValueError, match='eager FP32 reference unavailable'):
        ref(sample)


@pytest.mark.parametrize('proposal', [True, False])
def test_fp16_native_rejection_can_reveal_a_valid_island(proposal):
    attempted = []
    def prepare(route):
        attempted.append(route)
        if route == NATIVE:
            exc = AssertionError('native output differs from eager FP32')
            exc.f06_precision_proposals = (ROUTE,) if proposal else ()
            raise exc
        assert route == ROUTE
        return lambda x: x + 1, set(), True
    def validate(result):
        assert result == 12
    record = {}
    with patch('triton.experimental.graph_fusion._resource_benchmark.end_to_end', return_value=[1.]):
        if proposal:
            run, selected = select_p800_inference_paths(prepare, 11, validate, record, dtype='float16')
            assert selected == ROUTE and run(11) == 12 and list(record['candidates']) == [ROUTE]
        else:
            with pytest.raises(RuntimeError, match='No validated P800 inference path'):
                select_p800_inference_paths(prepare, 11, validate, record, dtype='float16')
    assert record['preparation'][NATIVE]['state'] == 'rejected'
    assert attempted == ([NATIVE, ROUTE] if proposal else [NATIVE])


def test_unrounded_fp32_reference_rejects_error_hidden_by_final_fp16_rounding():
    x = torch.tensor([1.], dtype=torch.float16)
    graph = fx.symbolic_trace(lambda a: (a.float() + .0004).half())
    record = dict(candidate_regions={NATIVE: []}, rejected=[])
    run = models._fp16_guard_decisions(graph, {NATIVE: graph}, record, dict(atol=.0001, rtol=0.), False)
    with torch.no_grad(), pytest.raises(RuntimeError, match='No whole-graph candidate passed FP32'):
        run(x)
    assert record['route'] is None and record['comparison'] == 'uncast_eager_fp32'


def test_hidden_double_precison_cannot_be_reported_as_fp32():
    graph = fx.symbolic_trace(lambda x: (x.double() + 1).float().half())
    ref = models._fp32_reference(graph)
    with pytest.raises(ValueError, match='non-FP32 floating tensor'):
        ref(torch.tensor([1.], dtype=torch.float16))


def _with_values(fn, *args):
    graph = fx.symbolic_trace(fn)
    class Observe(fx.Interpreter):
        def run_node(self, node):
            value = super().run_node(node)
            node.meta['example_value'] = value
            return value
    Observe(graph).run(*args)
    return graph


def test_f39_is_local_to_proven_half_store_followed_by_full_public_gate():
    x = torch.ones(4, dtype=torch.float16)
    graph = _with_values(lambda a: (a.float() + 2 ** -11).half().view(-1), x)
    record = dict(candidate_regions={NATIVE: []}, rejected=[])
    with torch.no_grad():
        run = models._fp16_guard_decisions(graph, {NATIVE: graph}, record, EXACT, False, public_fp32_validation=True)
        torch.testing.assert_close(run(x), x)
    proof = record['candidate_output_checks'][NATIVE][0]
    assert proof['elements_outside_uncast_tolerance'] == 4
    assert proof['elements_outside_final_round_tolerance'] == 0
    assert proof['subgraph_output_rounding']['proof'] == 'explicit_fp32_to_fp16'
    for override in (lambda a: torch.nextafter(a, torch.full_like(a, float('inf'))),
                     lambda a: torch.full_like(a, float('inf'))):
        r = dict(candidate_regions={NATIVE: []}, rejected=[])
        with torch.no_grad(), pytest.raises(RuntimeError, match='No whole-graph candidate passed FP32'):
            models._fp16_guard_decisions(graph, {NATIVE: override}, r, EXACT, False, public_fp32_validation=True)(x)
        assert not r['candidate_output_checks'][NATIVE][0]['passed']
    r = dict(candidate_regions={NATIVE: []}, rejected=[])
    with torch.no_grad(), pytest.raises(RuntimeError, match='No whole-graph candidate passed FP32'):
        models._fp16_guard_decisions(graph, {NATIVE: graph}, r, EXACT, False)(x)


def test_one_sdk_store_cannot_relax_another_half_leaf():
    x = torch.ones(4, dtype=torch.float16)
    graph = _with_values(lambda a: (a + .0004, torch.relu((a.float() + .0004).half())), x)
    record = dict(candidate_regions={ROUTE: [dict(contracts={'add':'P800_M06'})]}, rejected=[])
    with torch.no_grad(), pytest.raises(RuntimeError, match='No whole-graph candidate passed FP32'):
        models._fp16_guard_decisions(graph, {ROUTE: graph}, record, EXACT, False, public_fp32_validation=True)(x)
    first, second = record['candidate_output_checks'][ROUTE]
    assert first['passed'] and first['subgraph_output_rounding']['proof'].startswith('P800_M06')
    assert not second['passed'] and 'subgraph_output_rounding' not in second


def test_export_of_half_storage_as_float_cannot_contain_a_value_between_half_bins():
    x = torch.full((4,), 2048., dtype=torch.float16)
    graph = _with_values(lambda a: (a.float()+1).half().float(), x)
    r = dict(candidate_regions={NATIVE: []}, rejected=[])
    wrong = lambda a: a.float()+1
    with torch.no_grad(), pytest.raises(RuntimeError, match='not representable'):
        models._fp16_guard_decisions(graph, {NATIVE: wrong}, r, dict(atol=.003, rtol=.003), False,
                                     public_fp32_validation=True)(x)
    r = dict(candidate_regions={NATIVE: []}, rejected=[])
    with torch.no_grad():
        fn = models._fp16_guard_decisions(graph, {NATIVE: graph}, r, dict(atol=.003, rtol=.003), False,
                                          public_fp32_validation=True)
        assert torch.equal(fn(x), x.float())


@pytest.mark.parametrize('spelling', ['method', 'type_as', 'aten_packet'])
def test_all_fp32_graph_selections_validate_plain_widened_storage(spelling):
    x = torch.full((4,), 2048., dtype=torch.float16)
    def fn(a):
        value = a.float() + 1
        if spelling == 'method':
            return value.half().float()
        if spelling == 'type_as':
            return value.type_as(a).type_as(value)
        return torch.ops.aten._to_copy(torch.ops.aten._to_copy(value, dtype=torch.float16), dtype=torch.float32)
    graph = _with_values(fn, x)
    ref = models._fp32_reference(graph, (x,))
    assert set(ref._f06_widened_stores) == {0}
    wrong = lambda a: a.float()+1
    record = dict(candidate_regions={'promoted': []}, rejected=[])
    call = models._SelectGraph({'promoted': wrong}, ref, dict(atol=.003, rtol=.003), record)
    with torch.no_grad(), pytest.raises(RuntimeError, match='not representable'):
        call(x)


@pytest.mark.parametrize('alias', ['dtype_view', 'identity_cast'])
def test_written_alias_does_not_certify_fresh_subgraph_store(alias):
    x = torch.ones(4, dtype=torch.float16)
    def fn(x):
        low = (x.float() + .0004).half()
        target = low.view(torch.float32) if alias == 'dtype_view' else low.half()
        target.zero_()
        return low
    graph = _with_values(fn, x)
    assert models._verified_fp16_graph_exits(graph, []) == ({}, {})


def test_cached_fp32_promotion_fails_widened_store_check_before_reselection():
    x = torch.full((2,), 2048., dtype=torch.float16)
    graph = _with_values(lambda a: (a.float()+1).half().float(), x)
    tol = dict(atol=.003, rtol=.003)
    reference = models._fp32_reference(graph, (x,))
    hit = dict(candidate_regions={'promoted': []}, rejected=[], route_cache={})
    fresh = dict(candidate_regions={'original': []}, rejected=[], route_cache={})
    def retry():
        return models._SelectGraph({'original': graph}, reference, tol, fresh, preferred_valid='original')
    run = models._SelectGraph({'promoted': lambda a: a.float()+1}, reference, tol, hit, retry=retry)
    with torch.no_grad():
        assert torch.equal(run(x), x.float())
    assert fresh['route_cache']['state'] == 'reselected'
    assert 'not representable' in fresh['route_cache']['replay_rejections'][0]['error']


def test_keyword_dtype_view_is_not_a_numeric_fp16_export():
    x = torch.ones(4, dtype=torch.float16)
    graph = _with_values(lambda a: (a.float()+1).half().view(dtype=torch.float32), x)
    assert models._verified_fp16_graph_exits(graph, []) == ({}, {})
    output = next(n for n in graph.graph.nodes if n.op == 'output')
    assert models._declared_output_storage(output.args[0]) is None


@pytest.mark.parametrize('method', ['__neg__', '__abs__', '__mul__', '__add__', '__sub__', '__truediv__'])
def test_tensor_arithmetic_replay_requires_a_known_receiver(method):
    graph = fx.Graph()
    x = graph.placeholder('x')
    args = (x,) if method in ('__neg__', '__abs__') else (x, 2.)
    value = graph.call_method(method, args)
    graph.output(graph.call_method('fill_', (value, 1.)))
    assert not models._fp16_replay_safe(graph)
    x.meta['val'] = torch.ones(5)
    assert models._fp16_replay_safe(graph)
    assert models._calibration_writes(graph, recognize_functional_allocations=True) == ([], [])


def test_island_default_cast_arguments_and_layout():
    from triton.experimental.graph_fusion._fp32_compute_regions import _island_cast
    g = fx.Graph()
    x = g.placeholder('x')
    x.meta['val'] = torch.ones(4)
    cast = g.call_function(torch.ops.aten.to.dtype, (), {'self': x, 'dtype': torch.float16})
    cast.meta['val'] = x.meta['val'].half()
    assert _island_cast(cast) is x
    cast.args, cast.kwargs = (x, torch.float16, False, False), {'memory_format': torch.preserve_format}
    assert _island_cast(cast) is x
    for options in ({'memory_format': torch.contiguous_format}, {'non_blocking': True}, {'copy': True}):
        cast.args, cast.kwargs = (x, torch.float16), options
        assert _island_cast(cast) is None


@pytest.mark.skipif(not torch.cuda.is_available(), reason='P800 device required')
def test_p800_pointwise_packet_and_schedule_alias():
    from torch._inductor import config
    from torch._inductor.compile_fx import compile_fx
    from torch._inductor.utils import run_and_get_code
    from triton.experimental.graph_fusion._native_candidate_scope import native_candidate_scope
    from triton.experimental.graph_fusion._p800_inductor_gelu import _on_p800
    if not _on_p800(torch.device('cuda', 0)):
        pytest.skip('P800 device required')

    x = torch.ones((128, 512), dtype=torch.float16, device='cuda')
    gm = fx.symbolic_trace(lambda a: torch.negative(a))
    result = list(gm.graph.nodes)[1]
    result.meta['val'] = -x
    assert models._fp16_lm_regions(gm)[0]['anchor'] == result.name

    def broadcast(a, b):
        return (a + b) * .5

    x = torch.arange(65 * 127).remainder(31).reshape(65, 127).to(dtype=torch.bfloat16, device='cuda')
    bias = x[0].clone()
    for enabled in (False, True):
        def backend(graph, inputs):
            with native_candidate_scope(graph, packet_search=enabled):
                return compile_fx(graph, inputs)

        torch._dynamo.reset()
        with config.patch(fx_graph_cache=False):
            out, code = run_and_get_code(torch.compile(broadcast, backend=backend, fullgraph=True), x, bias)
        assert any('@packet_pointwise(' in s for s in code) == enabled
        assert torch.equal(out, broadcast(x, bias))
