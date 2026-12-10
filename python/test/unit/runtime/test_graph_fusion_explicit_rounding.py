"""M67 runs after island selection so only the authored, surviving narrowings round."""
import copy

import torch
import pytest
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion import _model_inductor as backend
from triton.experimental.graph_fusion._explicit_rounding import protect_explicit_rounding


def _mixed(x, y):
    wide = (x.float() + 1).half().float() - 2048
    rounded = (y.float() + 1).half()
    return wide, rounded.relu().float() - 2048, rounded.float()


def test_native_and_island_keep_their_own_rounding_on_the_same_captured_graph():
    x = torch.full((17, 67), 2048., dtype=torch.float16)
    y = x.clone()
    seen = []

    def candidate(graph, examples):
        call, regions = backend._compile_fp16_island_graph(graph, examples)
        assert len(regions) == 1
        seen.extend(regions[0]['removed_rounding_edges'])
        return call

    def native(graph, examples):
        return backend.compile_native_inductor(graph, examples, on_p800=False)

    with torch.no_grad():
        for compile_graph, first in ((native, 0), (candidate, 1)):
            compiled = torch.compile(_mixed, backend=compile_graph, fullgraph=True, dynamic=False)
            for args, expected in [((x, y), (first, 0, 2048.)), ((x + 2, y + 2), (3 if first else 4, 4, 2052.))]:
                for actual, value in zip(compiled(*args), expected, strict=True):
                    torch.testing.assert_close(actual, torch.full_like(actual, value), rtol=0, atol=0)
    assert len(seen) == 1


@pytest.mark.parametrize('dtype,midpoint', [(torch.float16, 2049.), (torch.bfloat16, 257.)])
def test_functional_cast_rounds_boundary_specials_and_retains_escaping_views(dtype, midpoint):
    x = torch.tensor([0., -0., midpoint, -midpoint, torch.nan, torch.inf, -torch.inf] * 7).reshape(7, 7).T

    def model(x):
        y = torch.ops.aten._to_copy.default(x, dtype=dtype)
        return y, y.T, y.to(torch.float32)

    with torch.no_grad():
        expected = model(x)
        fn = torch.compile(model, fullgraph=True,
                           backend=lambda g, xs: backend.compile_native_inductor(g, xs, on_p800=False))
        got = fn(x)
    assert torch._C._is_alias_of(got[0], got[1])
    assert not torch._C._is_alias_of(got[0], got[2])
    for actual, want in zip(got, expected, strict=True):
        torch.testing.assert_close(actual, want, rtol=0, atol=0, equal_nan=True, check_stride=True)
        assert torch.equal(torch.signbit(actual), torch.signbit(want))


def test_graphs_without_real_narrowing_keep_the_native_graph_and_aliases():
    for x, fn in [(torch.ones(3), lambda x: x.relu().float()),
                  (torch.ones(3).half(), lambda x: x.half()),
                  (torch.ones(3).half(), lambda x: x.to(dtype=torch.float16, copy=True))]:
        graph = make_fx(fn)(x)
        code = graph.code
        protect_explicit_rounding(graph)
        assert graph.code == code


@pytest.mark.parametrize('target', [torch.ops.aten.to, torch.ops.aten._to_copy, torch.ops.prims.convert_element_type])
def test_dynamo_keeps_overload_packets_for_authored_casts(target):
    def model(x):
        if target is torch.ops.prims.convert_element_type:
            return target(x, torch.float16).float()
        return target(x, dtype=torch.float16).float()

    def compile_graph(graph, examples):
        assert any(n.target is target for n in graph.graph.nodes)
        return backend.compile_native_inductor(graph, examples, on_p800=False)

    x = torch.full((16,), 2049., dtype=torch.float32)
    with torch.no_grad():
        got = torch.compile(model, backend=compile_graph, fullgraph=True)(x)
    torch.testing.assert_close(got, model(x), rtol=0, atol=0)


def test_reinterpretation_and_nonfloating_results_retain_values_dtype_and_aliases():
    def model(x, flags):
        return x.view(torch.int16), x.to(x.dtype), x.to(torch.int32), x > 0, flags.bool(), flags.half().float()

    def compile_graph(graph, examples):
        private = copy.deepcopy(graph)
        before = private.code
        protect_explicit_rounding(private)
        # view(dtype) reinterprets storage, and every bool is exactly representable in FP16.
        assert before == private.code
        return backend.compile_native_inductor(graph, examples, on_p800=False)

    x = torch.arange(-8, 8).half()[::2]
    with torch.no_grad():
        args = x, x > 0
        outputs = torch.compile(model, backend=compile_graph, fullgraph=True)(*args)
        assert torch._C._is_alias_of(outputs[0], x) and torch._C._is_alias_of(outputs[1], x)
        assert torch._C._is_alias_of(outputs[4], args[1])
        for actual, expected in zip(outputs, model(*args), strict=True):
            torch.testing.assert_close(actual, expected, rtol=0, atol=0, check_stride=True)


@pytest.mark.parametrize('geometry', ['sliced', 'broadcast'])
def test_integer_narrowing_and_noncontiguous_output_layout(geometry):
    # Unlike int8 and bool, int64 may not be exactly representable in FP16.
    base = torch.arange(2048, 2080).reshape(4, 8)
    x = base[:, ::2] if geometry == 'sliced' else base[:1].expand(4, 8)

    def model(x):
        y = x.to(torch.float16)
        return y, y.float(), y > 2048, y.to(torch.int32)

    with torch.no_grad():
        fn = torch.compile(model, fullgraph=True,
                           backend=lambda g, xs: backend.compile_native_inductor(g, xs, on_p800=False))
        got = fn(x)
    for actual, expected in zip(got, model(x), strict=True):
        torch.testing.assert_close(actual, expected, rtol=0, atol=0, check_stride=True)


@pytest.mark.parametrize('packet', [False, True])
def test_default_compiled_winner_preserves_nonisland_rounding_on_hot_inputs(packet):
    from unittest.mock import patch
    from triton.experimental.graph_fusion import compile_model

    class Mixed(torch.nn.Module):
        def forward(self, x, y):
            licensed = (x.float() + 1).half().float() - 2048
            intermediate = y.float() + 1
            rounded = torch.ops.aten.to(intermediate, torch.float16) if packet else intermediate.half()
            return licensed, rounded.relu().float() - 2048, rounded.float()

    def prefer_compiled(routes, args, **kwargs):
        assert 'inductor_f06_fp32' not in routes and 'inductor_f06' in routes
        return {name: [1. if name == 'inductor_f06' else 2.] for name in routes}

    audit = []
    inputs = [torch.ones((4, 11), dtype=torch.float16) for _ in range(2)]
    with torch.no_grad(), patch('triton.experimental.graph_fusion._resource_benchmark.paired_end_to_end',
                                prefer_compiled):
        run = compile_model(Mixed().eval(), tolerance=dict(atol=.003, rtol=.003),
                            audit=audit, fullgraph=True, vendor_capture=False)
        run(*inputs)
        for v in (2048., 1., 2050.):
            for arg in inputs:
                arg.fill_(v)
            result = run(*inputs)
            for actual, expected in zip(result, Mixed()(*inputs), strict=True):
                torch.testing.assert_close(actual, expected, rtol=0, atol=0)
    assert len(audit) == 1 and audit[0]['route'] == 'inductor_f06'
    assert any(rejection['reason'] == 'observable intermediate rounding' for rejection in audit[0]['rejected'])
