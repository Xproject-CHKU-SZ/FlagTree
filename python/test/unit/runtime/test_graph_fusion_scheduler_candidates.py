"""FX should only commit candidates that need a P800-specific emitter."""
from types import SimpleNamespace

import pytest
import torch
from torch._subclasses.fake_tensor import FakeTensorMode
from torch.fx.experimental.proxy_tensor import make_fx

from triton.experimental.graph_fusion import _engine_runtime as engine
from triton.experimental.graph_fusion import _p800_global_fusion as fusion


@pytest.fixture(autouse=True)
def isolate_tiles(monkeypatch):
    monkeypatch.setenv("FLAGTREE_P800_BUFFER_FUSION", "0")
    monkeypatch.setenv("FLAGTREE_P800_STORAGE_CONTRACT", "off")


def _graph(fn):
    # Trace views on CPU, then use CUDA fake metadata without touching a driver.
    gm = make_fx(fn, tracing_mode="fake")(torch.randn(8, 64))
    with FakeTensorMode():
        for node in gm.graph.nodes:
            val = node.meta.get("val")
            if isinstance(val, torch.Tensor):
                node.meta["val"] = torch.empty_strided(val.shape, val.stride(), device="cuda:0")
    return gm


def test_shared_pointwise_stays_aten():
    def fn(x):
        y = x + 1
        return y * 2, y.neg(), y

    gm = _graph(fn)
    graph = gm.graph
    plan, = fusion.fuse_graph(gm)
    assert gm.graph is graph
    assert plan["deferred_pointwise"] == 3
    assert plan["tile_families"] == plan["candidates"] == 0
    x = torch.randn(8, 64)
    torch.testing.assert_close(gm(x), fn(x))


def test_indexed_tile_does_not_capture_unrelated_pointwise():
    def fn(x):
        y = x.neg()
        return y[:, :32] * y[:, 32:], (x + 1).tanh()

    gm = _graph(fn)
    plan, tile = fusion.fuse_graph(gm)
    assert plan["deferred_pointwise"] == 2
    assert tile["kind"] == "indexed"
    assert plan["indexed_boundaries"][0]["selected"] == "direct"
    assert any(n.target == torch.ops.aten.tanh.default for n in gm.graph.nodes)
    x = torch.randn(8, 64)
    torch.testing.assert_close(gm(x), fn(x))


def test_identical_local_cover_compiled_once(monkeypatch):
    gm = _graph(lambda x: (x + 1).neg())
    monkeypatch.setenv("FLAGTREE_P800_ENGINE_SCHEDULE", "auto")
    monkeypatch.setattr(engine, "install_codegen", lambda: None)
    monkeypatch.setattr(engine, "cost_profile", lambda: {})
    monkeypatch.setattr(engine, "bind", lambda result, *args: result)
    placements = []

    def compile_graph(module):
        placements.append(engine._active.get()[2])
        return SimpleNamespace(current_callable=module, mutated_input_idxs=[], output_strides=[])

    audit = {}
    engine.compile_plans(gm, (), {}, compile_graph, audit)
    assert placements == ["local", "from-join", "rows"]
    covers = audit["graph_fusion"][-1]["covers"]
    assert covers["materialized"]["duplicate_of"] == "fused"
    assert covers["fused"]["scheduler"] == {"scored_pairs": 0, "private_edges": 0}



@pytest.mark.parametrize("materialize", [False, True])
def test_native_view_readers_do_not_force_a_no_fuse_buffer(materialize):
    def fn(x):
        y = x.exp()
        return y[:, :32] * y[:, 32:], y

    gm = _graph(fn)
    plan, = fusion.fuse_graph(gm, materialize=materialize)
    assert plan["indexed_boundaries"][0]["selected"] == "materialize"
    assert any(n.target == torch.ops.aten.exp.default for n in gm.graph.nodes)
    x = torch.randn(8, 64)
    torch.testing.assert_close(gm(x), fn(x))


def test_selected_indexed_tile_keeps_shared_source_through_views():
    def fn(x):
        shared = x.exp()
        y = x.neg()
        return y[:, :32] * y[:, 32:] + shared[:, :32], shared

    gm = _graph(fn)
    records = fusion.fuse_graph(gm)
    assert any(r["kind"] == "indexed" for r in records)
    assert any(r.get("shared_buffer") for r in records)
    x = torch.randn(8, 64)
    torch.testing.assert_close(gm(x), fn(x))


def test_linear_epilogue_and_clamp_are_replay_only():
    from triton.experimental.graph_fusion import _p800_linear_epilogue as linear

    graph = torch.fx.Graph()
    x, weight, bias = [graph.placeholder(k) for k in ("x", "weight", "bias")]
    product = graph.call_function(linear._linear_epilogue._opoverload, (x, weight, bias, False))
    clamp = graph.call_function(torch.ops.aten.clamp_min.default, (product, 0.0))
    graph.output(clamp)
    assert engine.replay_barriers(torch.fx.GraphModule({}, graph)) == []
    assert "linear_epilogue" not in engine._PURE_P800
    clamp.target = torch.ops.aten.clamp_min_.default
    assert engine.replay_barriers(torch.fx.GraphModule({}, graph)) == [str(clamp.target)]
