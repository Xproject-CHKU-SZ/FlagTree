"""Check operator identity, precision contracts, argument order and all public returns."""
import operator

import pytest
import torch
from torch import fx
from torch.nn import functional as F

from triton.experimental.graph_fusion import _p800_flat as flat
from triton.experimental.graph_fusion import _p800_reduce as reduce
from triton.experimental.graph_fusion import _p800_dsa as dsa


def silu(x):
    # A perfectly valid user function with a coincidentally familiar name.
    return x.square()


def add(x, y):
    return x - y


def make_graph(which):
    g = fx.Graph()
    a, b = g.placeholder('a'), g.placeholder('b')
    if which == 'mul_out':
        out = g.call_function(torch.mul, (a, b), {'out': a})
        g.output(g.call_function(torch.sum, (out, -1)))
    else:
        if which == 'named':
            z = g.call_function(torch.add, (), {'input': b, 'other': a})
        else:
            z = g.call_function(add if which == 'wrong_add' else operator.add, (a, a if which == 'repeated' else b))
        if which in ('named', 'repeated', 'wrong_add', 'softmax_dup'):
            y = g.call_function(torch.softmax, (z, -1))
        elif which == 'swapped_affine':
            w, bias = g.placeholder('w'), g.placeholder('bias')
            y = g.call_function(F.layer_norm, (z, (47,), bias, w))
        elif which == 'decoy':
            y = g.call_function(silu, (z,))
        elif which == 'side_effect':
            g.call_method('zero_', (b,))
            y = g.call_function(F.silu, (z,))
        elif which == 'method':
            y = g.call_method('relu', (z,))
        elif which == 'inplace':
            y = g.call_function(F.silu, (z,), {'inplace': True})
        elif which == 'keyword':
            y = g.call_function(F.silu, (), {'input': z})
        else:
            y = g.call_function(F.silu, (z,))
        g.output((y, y) if which in ('dup', 'softmax_dup') else (y, 0) if which == 'metadata' else y)
    return fx.GraphModule({}, g)


@pytest.mark.parametrize('dtype', [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize('kind', ['keyword', 'decoy', 'inplace', 'dup', 'metadata', 'side_effect', 'method'])
def test_flat_requires_exact_pure_expression(dtype, kind):
    x, b = torch.randn(13, 47).to(dtype), torch.randn(47).to(dtype)
    graph = make_graph(kind)
    spec = flat.match(graph, [x, b])
    assert (spec is not None) == (kind in ('method', 'keyword'))
    if spec:
        torch.testing.assert_close(graph(x, b), (x+b).relu() if kind == 'method' else F.silu(x+b))


@pytest.mark.parametrize('dtype', [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize('other', [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize('layout', ['plain', 'slice', 'expand', 'transposed'])
def test_operand_precision_and_layout(dtype, other, layout):
    a = torch.randn(13, 47).to(dtype)
    b = torch.randn(47).to(other)
    if layout == 'slice':
        b = torch.randn(94, dtype=other)[::2]
    if layout == 'expand':
        b = torch.randn(1, dtype=other).expand(47)
    if layout == 'transposed':
        a = torch.randn(47, 13, dtype=dtype).t()
    expected = dtype == other and layout == 'plain'
    for kind, match in [('keyword', flat.match), ('named', reduce.match)]:
        gm = make_graph(kind)
        before = gm.code
        spec = match(gm, [a, b])
        assert (spec is not None) == expected
        assert before == gm.code
        assert gm(a, b).dtype == torch.promote_types(dtype, other)


@pytest.mark.parametrize('dtype', [torch.float16, torch.bfloat16, torch.float32])
@pytest.mark.parametrize('kind', ['repeated', 'softmax_dup', 'swapped_affine', 'wrong_add', 'mul_out'])
def test_reduction_checks_exact_arguments(dtype, kind, monkeypatch):
    monkeypatch.setenv('FLAGTREE_FALLBACK_HEURISTIC', '0')
    x, b = torch.randn(13, 47).to(dtype), torch.randn(47).to(dtype)
    args = [x, b]
    if kind == 'swapped_affine':
        args.extend([torch.ones_like(b), torch.zeros_like(b)])
    gm = make_graph(kind)
    assert reduce.match(gm, args) is None


@pytest.mark.parametrize('kind', ['repeat', 'normal', 'out', 'unrelated', 'alias', 'metadata'])
def test_dsa_real_product_and_outputs(kind):
    a, b = torch.randn(64, 1024), torch.randn(1024)
    g = fx.Graph()
    x, y = g.placeholder('x'), g.placeholder('y')
    if kind == 'unrelated':
        g.call_method('zero_', (y,))
    if kind == 'alias':
        z = g.call_function(torch.multiply, (), {'other': y, 'input': x})
    else:
        z = g.call_function(torch.mul, (x, x if kind == 'repeat' else y), {'out': x} if kind == 'out' else {})
    s = g.call_method('sum', (z, -1))
    g.output((s, 1) if kind == 'metadata' else s)
    spec = dsa.match(fx.GraphModule({}, g), (a, b))
    assert (spec is not None) == (kind in ('normal', 'alias'))
