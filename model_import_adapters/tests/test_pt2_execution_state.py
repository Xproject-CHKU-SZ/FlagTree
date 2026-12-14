"""Synthetic execution-view state checks; not device acceptance."""
from types import SimpleNamespace
from unittest.mock import patch
import torch
from model_import_adapters.pt2_compile_compat import pt2_execution_module


def test_unaffected_runtime_returns_original():
    graph = torch.fx.symbolic_trace(torch.nn.Linear(2, 2))
    with patch.object(torch, "__version__", "2.9.0"):
        view, report = pt2_execution_module(graph)
    assert view is graph
    assert report["active"] is False


def test_affected_runtime_shares_state_bytecode_and_hooks():
    graph = torch.fx.symbolic_trace(torch.nn.Linear(2, 2))
    hook = graph.register_forward_pre_hook(lambda module, args: None)
    with patch.object(torch, "__version__", "2.7.0"), patch(
        "model_import_adapters.pt2_compile_compat.inspect.getsource",
        return_value="self._orig_gm_meta = [",
    ):
        view, report = pt2_execution_module(graph)
    assert view is not graph
    assert report["active"]
    assert view.forward.__code__.co_code == graph.forward.__code__.co_code
    assert view._forward_pre_hooks == graph._forward_pre_hooks
    for key, value in graph.state_dict(keep_vars=True).items():
        assert view.state_dict(keep_vars=True)[key] is value
    hook.remove()


def test_non_graphmodule_rejected():
    import pytest
    with pytest.raises(TypeError):
        pt2_execution_module(torch.nn.Linear(2, 2))
