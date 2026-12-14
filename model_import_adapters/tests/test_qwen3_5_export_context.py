"""Offline state-restoration contract; no vendor model acceptance."""
import sys
from types import ModuleType
from unittest.mock import patch
import pytest
import torch
from model_import_adapters.qwen3_5_export_compat import canonical_qwen_export, CoreSiLU


class Qwen3_5MLP(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.act_fn = torch.nn.SiLU()
        self.weight = torch.nn.Parameter(torch.ones(1))


@pytest.mark.parametrize("fail", [False, True])
def test_context_restores_model_and_module_on_all_exits(fail):
    names = ["transformers", "transformers.models", "transformers.models.qwen3_5",
             "transformers.models.qwen3_5.modeling_qwen3_5"]
    modules = {name: ModuleType(name) for name in names}
    for parent, child in zip(names, names[1:]):
        setattr(modules[parent], child.rsplit(".", 1)[-1], modules[child])
    qwen = modules[names[-1]]
    qwen.ACT2FN = {"silu": object()}
    qwen.is_torchdynamo_exporting = lambda: False
    original_map, original_flag = qwen.ACT2FN, qwen.is_torchdynamo_exporting
    model = Qwen3_5MLP()
    activation, weight = model.act_fn, model.weight
    with patch.dict(sys.modules, modules):
        try:
            with canonical_qwen_export(model):
                assert isinstance(model.act_fn, CoreSiLU)
                assert qwen.is_torchdynamo_exporting()
                if fail:
                    raise ValueError("intentional")
        except ValueError as exc:
            assert fail and str(exc) == "intentional"
    assert model.act_fn is activation
    assert model.weight is weight
    assert qwen.ACT2FN is original_map
    assert qwen.is_torchdynamo_exporting is original_flag
