"""Public sparse coordinates, discrete leaves and fresh result storage."""
from types import SimpleNamespace

import pytest

torch = pytest.importorskip("torch")
from triton.experimental.graph_fusion import _resource_benchmark as bench
from triton.experimental.graph_fusion._model_precision import compare_model_outputs

FLOATING = [torch.float32, torch.float16, torch.bfloat16, torch.float64]
TYPES = FLOATING + [torch.int64, torch.int32, torch.int16, torch.uint8, torch.bool]
TOL = {"atol": .003, "rtol": .003}


@pytest.mark.parametrize("dtype", [torch.int64, torch.int32, torch.int16, torch.uint8, torch.bool])
@pytest.mark.parametrize("score", FLOATING)
def test_exact_discrete_leaves(dtype, score):
    value = 1 if dtype == torch.bool else 128 if dtype == torch.uint8 else 10000
    indices = torch.tensor([value], dtype=dtype)
    changed = torch.tensor([value - 1], dtype=dtype)
    # A loose user-supplied tolerance can apply to scores only.
    tol = dict(atol=1., rtol=.003) if dtype in (torch.uint8, torch.bool) else TOL
    x = torch.ones(2, dtype=score)
    bench.assert_close((x, indices.clone()), (x, indices), tol)
    with pytest.raises(AssertionError):
        bench.assert_close((x, changed), (x, indices), tol)


@pytest.mark.parametrize("dtype", TYPES)
def test_fresh_empty_has_no_storage_conflict(dtype):
    x = torch.empty(3, 0, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda x: x.clone())
    assert bench.validate(gm, gm, (x,), TOL)["repeat"]


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("cross_leaf", [False, True])
def test_fifth_call_overlap_with_first(dtype, cross_leaf):
    x = torch.ones(5, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda a: (a.clone(), a.clone()))
    bank = torch.zeros(6, dtype=dtype)
    count = 0

    def candidate(t):
        nonlocal count
        count += 1
        if count == 1:
            return bank[:5].copy_(t), t.clone()
        if count == 5:
            if cross_leaf:
                return t.clone(), bank[:5].copy_(t)
            return bank[1:].copy_(t), t.clone()
        return t.clone(), t.clone()

    with pytest.raises(AssertionError, match="storage reused"):
        bench.validate(candidate, gm, (x,), TOL)


@pytest.mark.parametrize("dtype", TYPES)
def test_disjoint_views_of_same_fresh_result(dtype):
    x = torch.ones(6, dtype=dtype)

    def pair(t):
        y = t.clone()
        return y[:3], y[3:]

    gm = torch.fx.symbolic_trace(pair)
    assert bench.validate(gm, gm, (x,), TOL)["repeat"]


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("alias", ["input", "buffer"])
def test_replay_does_not_poison_offset_view(monkeypatch, dtype, alias):
    x = torch.ones(7, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda a: a[1:].clone())
    gm.register_buffer("constant", x.clone())
    out = (x if alias == "input" else gm.constant)[1:]
    graph = SimpleNamespace(replay=lambda: None)
    monkeypatch.setattr(torch.cuda, "is_current_stream_capturing", lambda: False)
    monkeypatch.setattr(torch.cuda, "synchronize", lambda: None)
    monkeypatch.setattr(bench, "_capture", lambda *args: (graph, out))
    with pytest.raises(AssertionError, match="aliases input"):
        bench.GraphMeasurement(gm, gm, (x,), TOL, calls=1)
    assert torch.equal(x, torch.ones_like(x))
    assert torch.equal(gm.constant, torch.ones_like(x))


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("gate", ["public", "eager", "uncast"])
@pytest.mark.parametrize("what", ["order", "duplicate", "zero"])
def test_sparse_coo_noncanonical_storage(dtype, gate, what):
    coords = torch.tensor([[0, 0, 1, 2]])
    entries = torch.tensor([1., 2., 3., 0.])
    ref = torch.sparse_coo_tensor(coords, entries, (4,))
    good = ref.to(dtype)
    if what == "order":
        coords, entries = coords.flip([1]), entries.flip([0])
    elif what == "duplicate":
        entries = torch.tensor([2., 1., 3., 0.])
    else:
        coords = torch.tensor([[0, 0, 1, 3]])
    changed = torch.sparse_coo_tensor(coords, entries.to(dtype), (4,))
    assert torch.equal(changed.float().to_dense(), ref.to_dense())
    opts = {"eager_baseline": good} if gate == "eager" else {"uncast_reference": gate == "uncast"}
    compare_model_outputs(good, ref, TOL, output_template=good, **opts)
    with pytest.raises(AssertionError):
        compare_model_outputs(changed, ref, TOL, output_template=good, **opts)


@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("layout", [torch.sparse_csr, torch.sparse_csc, torch.sparse_bsr, torch.sparse_bsc])
@pytest.mark.parametrize("eager", [False, True])
def test_compressed_coordinates_even_with_zero_payload(dtype, layout, eager):
    size = (2, 2)
    block = layout in (torch.sparse_bsr, torch.sparse_bsc)
    payload = torch.zeros((1, 1, 1) if block else (1,))

    def make(position):
        return torch.sparse_compressed_tensor(torch.tensor([0, 1, 1]), torch.tensor([position]),
                                              payload, size, layout=layout)

    ref = make(0)
    good, changed = ref.to(dtype), make(1).to(dtype)
    args = {"eager_baseline": good} if eager else {}
    compare_model_outputs(good, ref, TOL, **args)
    with pytest.raises(AssertionError):
        compare_model_outputs(changed, ref, TOL, **args)
    if eager:
        with pytest.raises(AssertionError):
            compare_model_outputs(good, ref, TOL, eager_baseline=changed)
