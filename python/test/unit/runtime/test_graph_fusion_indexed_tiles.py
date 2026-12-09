import pytest
import torch
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion import _p800_global_fusion as fusion
from triton.experimental.graph_fusion._indexed_tile import pullback


def test_composed_indices():
    x = torch.empty(6, 9)
    gm = make_fx(lambda x: x[1::2, 2:8:2].T, tracing_mode='fake')(x)
    # aten.t is not a general permutation spelled in the producer's ABI.
    sliced = [n for n in gm.graph.nodes if n.target == torch.ops.aten.slice.Tensor][-1]
    access = pullback(sliced, (3, 3))
    assert access.indices == ((1, 0, 2), (2, 1, 2))


def test_permuted_broadcast_reaches_the_original_producer():
    x = torch.empty(3, 1, 8)
    gm = make_fx(lambda x: x.permute(2, 0, 1)[1::2], tracing_mode='fake')(x)
    view = next(n for n in reversed(list(gm.graph.nodes)) if n.op == 'call_function')
    access = pullback(view, (4, 3, 7))
    assert access.root.op == 'placeholder'
    assert access.indices == ((0, 1, 1), (0, 2, 0), (1, 0, 2))


@pytest.mark.skipif(not torch.cuda.is_available(), reason='requires the target backend')
def test_indexed_reader_preserves_values_before_input_mutation(monkeypatch):
    monkeypatch.setenv('FLAGTREE_P800_BUFFER_FUSION', '0')
    monkeypatch.setenv('FLAGTREE_P800_STORAGE_CONTRACT', 'off')
    def fn(x):
        saved = x.neg()
        x.add_(4)
        return saved[:, 1::2] * saved[:, ::2]
    x = torch.randn(32, 64, device='cuda')
    gm = make_fx(fn, tracing_mode='fake')(x)
    records = fusion.fuse_graph(gm)
    plan = next(r for r in records if r['kind'] == 'global_plan')
    edge, = plan['indexed_boundaries']
    assert (edge['reason'], edge['selected']) == ('intervening_effect', 'materialize')
    torch.testing.assert_close(gm(x.clone()), fn(x.clone()))


@pytest.mark.skipif(not torch.cuda.is_available(), reason='requires the target backend')
@pytest.mark.parametrize('shared', [False, True])
def test_choose_boundary(shared, monkeypatch):
    monkeypatch.setenv('FLAGTREE_P800_BUFFER_FUSION', '0')
    monkeypatch.setenv('FLAGTREE_P800_STORAGE_CONTRACT', 'off')
    def fn(x):
        s = torch.exp(x) if shared else torch.neg(x)
        y = s[:, :32] * s[:, 32:]
        return (y, s) if shared else y

    x = torch.randn(48, 64, device='cuda')
    gm = make_fx(fn, tracing_mode='fake')(x)
    records = fusion.fuse_graph(gm)
    plan = next(rec for rec in records if rec['kind'] == 'global_plan')
    edge, = plan['indexed_boundaries']
    assert edge['reason'] is None
    assert edge['maps'][0][-1] == (0, 1, 1)
    assert edge['maps'][1][-1] == (32, 1, 1)
    assert edge['selected'] == ('materialize' if shared else 'direct')
    assert torch.utils._pytree.tree_all(
        torch.is_tensor, gm(x))
    torch.testing.assert_close(gm(x), fn(x))
