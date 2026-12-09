from unittest.mock import Mock, patch

import pytest
import torch
from torch._subclasses.fake_tensor import FakeTensorMode
from torch.fx import Graph, GraphModule

from triton.experimental.graph_fusion._p800_projection_residual import route_projection_residual

aten = torch.ops.aten


def test_projection_uses_active_addmm_lowering():
    from torch._inductor.lowering import lowerings
    from triton.experimental.graph_fusion import _p800_projection_residual as projection
    args = (object(), object(), object())
    active = Mock(return_value=17)
    with patch.dict(lowerings, {aten.addmm.default: active}):
        assert projection._lower(*args) == 17
    active.assert_called_once_with(*args)


def test_residual_row_candidate_preserves_graph_and_mode(monkeypatch):
    from triton.experimental.graph_fusion import _p800_row_fusion as row
    monkeypatch.setenv('FLAGTREE_P800_TILE_FUSION', 'global')
    monkeypatch.setattr(row, '_on_p800', lambda _: True)
    monkeypatch.setattr(row, 'toolchain_available', lambda: True)
    g = Graph()
    with FakeTensorMode():
        x, r = g.placeholder('x'), g.placeholder('r')
        x.meta['val'] = r.meta['val'] = torch.empty(16, 64, device='cuda')
        add = g.call_function(aten.add.Tensor, (x, r))
        add.meta['val'] = x.meta['val']
        norm = g.call_function(aten.layer_norm.default, (add, [64]))
        norm.meta['val'] = x.meta['val']
        g.output((norm, add))
    gm = GraphModule({}, g)
    original = gm.code
    assert row.has_residual_norm_plan(gm) and gm.code == original
    with pytest.raises(RuntimeError, match='abort'):
        with row.prefer_row_producers():
            assert row.mode() == 'auto'
            assert row.discover(gm, 'layernorm')[0]['extra_output']
            raise RuntimeError('abort')
    assert row.mode() == 'global'
    assert not row.has_residual_norm_plan(gm)


@pytest.mark.parametrize('case', ['dense', 'matrix', 'shared', 'intervening', 'bias', 'scaled', 'narrow', 'expansion'])
def test_full_residual_contract(case):
    g = Graph()
    m, k, n = 512, 544, 512 if case != 'expansion' else 560
    dtype = torch.float16 if case == 'narrow' else torch.float32
    with FakeTensorMode():
        def tensor(name, t):
            node = g.placeholder(name)
            node.meta['val'] = t
            return node
        def apply(fn, *args, **kwargs):
            node = g.call_function(fn, args, kwargs)
            node.meta['val'] = fn(*(v.meta['val'] if isinstance(v,torch.fx.Node) else v for v in args),**kwargs)
            return node
        a = tensor('a', torch.empty(m,k,dtype=dtype,device='cuda'))
        w = tensor('w', torch.empty(n,k,dtype=dtype,device='cuda').T)
        shape = (m,n) if case == 'matrix' else (2,m//2,n)
        r = tensor('r', torch.empty((n,) if case=='bias' else shape,dtype=dtype,device='cuda'))
        mm = apply(aten.mm.default,a,w)
        view = mm if case=='matrix' else apply(aten.view.default,mm,list(shape))
        if case=='intervening':
            apply(aten.zero_.default,a)
        result = apply(aten.add.Tensor,r,view,alpha=2 if case=='scaled' else 1)
    g.output((result,mm) if case=='shared' else result)
    model = GraphModule({},g)
    hit = case in ('dense','matrix')
    assert route_projection_residual(model) == int(hit)
    if hit:
        data = torch.randn(m,k)
        weights = torch.randn(n,k).T
        residual = torch.randn(shape)
        want = residual + (data @ weights).view(shape)
        got = model(data,weights,residual)
        torch.testing.assert_close(got,want,atol=0,rtol=0)
        assert got.stride() == want.stride()
    assert route_projection_residual(model) == 0
