"""Exercise layouts and raw tensor storage in resource candidate validation."""
import pytest

torch = pytest.importorskip("torch")
from triton.experimental.graph_fusion import _resource_benchmark as bench

TYPES = [torch.float32, torch.float16, torch.bfloat16, torch.float64]
INTEGRAL = [torch.int64, torch.int32, torch.int16, torch.uint8, torch.bool]
ZERO = {"atol": 0, "rtol": 0}


@pytest.mark.parametrize("dtype", TYPES + INTEGRAL)
def test_scalar_storage(dtype):
    x = torch.tensor(1, dtype=dtype)
    assert bench._tensor_bytes(x).numel() == x.element_size()
    gm = torch.fx.symbolic_trace(lambda x: x.clone())
    assert bench.validate(gm, gm, (x,), ZERO)["immutable"]


@pytest.mark.parametrize("dtype", TYPES + INTEGRAL)
@pytest.mark.parametrize("fail", [False, True])
def test_broadcast_restore(dtype, fail):
    a = torch.ones(2, dtype=dtype)
    b = a[1:].expand(3, 4)
    c = torch.ones(3, 4, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda b, c: b.clone() + c)

    def corrupt(b, c):
        b[1, 1].zero_()
        c.zero_()
        raise ValueError("bad candidate")

    if fail:
        with pytest.raises(ValueError, match="bad candidate"):
            bench.validate(corrupt, gm, (b, c), ZERO)
    else:
        assert bench.validate(gm, gm, (b, c), ZERO)["immutable"]
    assert torch.equal(a, torch.ones_like(a))
    assert torch.equal(c, torch.ones_like(c))


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("layout", ["transpose", "slice", "expand", "scalar"])
def test_validation_changed_keeps_layout(dtype, layout):
    x = torch.arange(24).to(dtype).reshape(4, 6)
    y = dict(transpose=x.t(), slice=x[:, ::2], expand=x[:1].expand(4, 6), scalar=x[0, 0])[layout]
    before = x.clone()
    changed, = bench._changed((y,))
    assert changed.dtype == dtype and changed.shape == y.shape
    assert changed.stride() == y.stride()
    assert not torch.equal(y, changed)
    assert torch.equal(x, before)


@pytest.mark.parametrize("dtype", TYPES)
def test_stale_transposed_candidate_rejected(dtype):
    value = torch.arange(24).to(dtype).reshape(4, 6).t()
    gm = torch.fx.symbolic_trace(lambda x: x.clone())

    def broken(x):
        return value.clone() if torch.isfinite(x).all() else x.clone()

    with pytest.raises(AssertionError):
        bench.validate(broken, gm, (value,), ZERO)


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("sign", [1., -1.])
def test_isolated_infinity_rejected(dtype, sign):
    x = torch.zeros(4, 7, dtype=dtype)
    b = torch.zeros(7, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda x, b: x + b)

    def broken(x, b):
        out = x + b
        if not torch.isnan(b).any():
            out = torch.where(b == sign * torch.inf, 0, out)
        return out

    with pytest.raises(AssertionError, match="special input 1"):
        bench.validate(broken, gm, (x, b), ZERO)


@pytest.mark.parametrize("dtype", TYPES)
def test_output_reuse_on_fifth_call(dtype):
    x = torch.ones(4, 7, dtype=dtype)
    gm = torch.fx.symbolic_trace(lambda a: a.clone())
    bank = [x.clone() for _ in range(4)]
    call = 0

    def broken(x):
        nonlocal call
        y = bank[call % 4]
        call += 1
        return y.copy_(x)

    with pytest.raises(AssertionError, match="storage reused"):
        bench.validate(broken, gm, (x,), ZERO)


@pytest.mark.parametrize("dtype", TYPES + INTEGRAL)
@pytest.mark.parametrize("expanded", [True, False])
@pytest.mark.parametrize("stale", [False, True])
def test_measurement_replay_guards(monkeypatch, dtype, expanded, stale):
    from types import SimpleNamespace
    x = torch.ones(1 if expanded else 4, 6, dtype=dtype).expand(4, 6)
    gm = torch.fx.symbolic_trace(lambda x: x.clone())
    out = x.clone()
    graph = SimpleNamespace(replay=lambda: None if stale else out.copy_(x))
    monkeypatch.setattr(torch.cuda, "is_current_stream_capturing", lambda: False)
    monkeypatch.setattr(torch.cuda, "synchronize", lambda: None)
    monkeypatch.setattr(bench, "_capture", lambda *args: (graph, out))
    if stale:
        with pytest.raises(AssertionError):
            bench.GraphMeasurement(gm, gm, (x,), ZERO, calls=1)
    else:
        assert bench.GraphMeasurement(gm, gm, (x,), ZERO, calls=1).fresh_data_passed
    assert torch.equal(x, torch.ones_like(x))


@pytest.mark.parametrize("dtype", TYPES)
@pytest.mark.parametrize("bias", [torch.float32, torch.float16, torch.bfloat16])
def test_mixed_layout_samples(dtype, bias):
    x = torch.arange(24).reshape(6, 4).to(dtype).t()
    b = torch.arange(6).to(bias).expand(4, 6)
    gm = torch.fx.symbolic_trace(lambda x, b: x + b)
    seen = []

    def candidate(u, v):
        seen.append((u.dtype, v.dtype, u.stride(), v.stride()))
        return u + v

    checks = bench.validate(candidate, gm, (x, b), ZERO)
    assert all(checks.values())
    assert set(seen) == {(x.dtype, b.dtype, x.stride(), b.stride())}
