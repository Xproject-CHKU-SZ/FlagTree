import pytest
import torch
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion._reduction_candidates import rewrite


def pooling(x, mask):
    activated = (x * mask).relu()
    return torch.max(activated.log1p().log1p(), dim=1, keepdim=True).values


@pytest.mark.parametrize("candidate", ["postmax", "tiled-postmax"])
@pytest.mark.parametrize("broadcast", [True, False])
@pytest.mark.parametrize("device", ["cpu", pytest.param("cuda", marks=pytest.mark.skipif(
    not torch.cuda.is_available(), reason="accelerator unavailable"))])
def test_reduction_candidate(candidate, broadcast, device):
    seed = torch.Generator().manual_seed(137)
    x = torch.randn(7, 5, 34, generator=seed)
    mask = torch.randint(0, 2, (1 if broadcast else 7, 5, 1), generator=seed).float()
    mask[:, 0] = 1
    x[0, 0, :10:2] = torch.tensor([torch.inf, -torch.inf, torch.nan, -0., 0.])
    x[0, 1:, 6:10:2] = -torch.inf
    x, mask = x.to(device)[:, :, ::2], mask.to(device)
    gm = make_fx(pooling, tracing_mode='fake')(x, mask)
    matches = rewrite(gm, candidate, tile_bytes=2 * 5 * 17 * 4)
    assert len(matches) == 1
    assert matches[0]['log_count'] == 2
    assert matches[0]['batch_tile'] == (2 if candidate == 'tiled-postmax' else None)
    expected, actual = pooling(x, mask).cpu(), gm(x, mask).cpu()
    torch.testing.assert_close(actual, expected, rtol=0, atol=0, equal_nan=True)
    assert torch.equal(torch.signbit(actual[actual == 0]), torch.signbit(expected[actual == 0]))


@pytest.mark.parametrize("function", [
    lambda x: x.relu().log1p().max(1),
    lambda x: x.log1p().max(1).values,
    lambda x: x.relu().log1p().sum(1),
    lambda x: (lambda y: (y.max(1).values, y))(x.relu().log1p()),
])
def test_preserves_ineligible_reductions(function):
    gm = make_fx(function, tracing_mode='fake')(torch.randn(3, 4))
    before = gm.code
    assert not rewrite(gm, 'postmax')
    assert before == gm.code
