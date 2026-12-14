"""Behavioral matching tests without SUPA hardware or a full model."""
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
import pytest
import torch

path = Path(__file__).with_name("unified_ir_compat.py")
spec = importlib.util.spec_from_file_location("supa_compat_fixture", path)
compat = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = compat
spec.loader.exec_module(compat)
aten = torch.ops.aten


def make_bmm(*, av=True, invalid=False):
    graph = torch.fx.Graph()
    left = graph.placeholder("left")
    right = graph.placeholder("right")
    if av:
        left = graph.call_function(aten._softmax.default, (left, -1, False))
        left = graph.call_function(aten.clone.default, (left,))
        left = graph.call_function(aten.expand.default, (left, [2, 3, 3]))
        left = graph.call_function(aten.view.default, (left, [2, 3, 3]))
        right = graph.call_function(aten.permute.default, (right, [0, 2, 1]))
        right = graph.call_function(aten.expand.default, (right, [2, 3, 4]))
        right = graph.call_function(aten.clone.default, (right,))
        right = graph.call_function(aten.view.default, (right, [2, 3, 4]))
    left.meta["val"] = torch.empty(2, 3, 3)
    right.meta["val"] = torch.empty(2, 5 if invalid else 3, 4)
    node = graph.call_function(aten.bmm.default, (left, right))
    node.meta["val"] = torch.empty(2, 3, 4)
    graph.output(node)
    return SimpleNamespace(graph=graph)


def test_av_matching_excludes_qk_and_invalid_inner_dimension():
    assert compat.bmm_report(make_bmm()).selected_ordinals == (0,)
    assert compat.bmm_report(make_bmm(av=False)).selected_ordinals == ()
    assert compat.bmm_report(make_bmm(invalid=True)).selected_ordinals == ()


@pytest.mark.parametrize("dims", [(-1,), (1, 1)])
def test_mask_cast_moves_before_expansion_without_changing_values(dims):
    graph = torch.fx.Graph()
    mask = graph.placeholder("attention_mask")
    value = torch.tensor([[1, 0, 1], [0, 1, 1]])
    mask.meta["val"] = value
    tail = mask
    for dim in dims:
        tail = graph.call_function(aten.unsqueeze.default, (tail, dim))
        value = value.unsqueeze(dim)
        tail.meta["val"] = value
    cast = graph.call_function(aten._to_copy.default, (tail,), {"dtype": torch.float32})
    cast.meta["val"] = value.float()
    graph.output(cast)
    gm = torch.fx.GraphModule({}, graph)
    calls = []
    program = SimpleNamespace(graph_module=gm, validate=lambda: calls.append(True))
    inputs = mask.meta["val"]
    expected = gm(inputs)
    hits = compat.adapt_masks(program)
    assert sum(map(len, hits.values())) == 1
    assert calls == [True]
    torch.testing.assert_close(gm(inputs), expected, atol=0, rtol=0)
    assert not any(compat.adapt_masks(program).values())


def test_non_attention_input_is_not_rewritten():
    graph = torch.fx.Graph()
    node = graph.placeholder("other_mask")
    node.meta["val"] = torch.ones(2, 3, dtype=torch.int64)
    cast = graph.call_function(aten._to_copy.default, (node,), {"dtype": torch.float32})
    assert compat._mask_kind(cast) is None


def test_bool_pointer_abi_is_scoped_to_supa(monkeypatch):
    import ast
    import os
    semantic = Path(__file__).resolve().parents[3] / "python/triton/language/semantic.py"
    parsed = ast.parse(semantic.read_text(encoding="utf-8"))
    function = next(n for n in parsed.body if isinstance(n, ast.FunctionDef)
                    and n.name == "_backend_keeps_i1_pointers")
    namespace = {"os": os}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(semantic), "exec"), namespace)
    for backend, expected in [("supa", True), ("xpu", False), ("ppu", False)]:
        monkeypatch.setenv("FLAGTREE_BACKEND", backend)
        assert namespace["_backend_keeps_i1_pointers"]() is expected
    monkeypatch.delenv("FLAGTREE_BACKEND", raising=False)
    assert namespace["_backend_keeps_i1_pointers"]() is False
