"""Fixed visual-input contract with mocked placement, not MLU inference."""
import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
import pytest
import torch


@pytest.fixture
def contract():
    outputs = ModuleType("transformers.modeling_outputs")
    outputs.BaseModelOutputWithPooling = SimpleNamespace
    transformer = ModuleType("transformers")
    transformer.modeling_outputs = outputs
    path = Path(__file__).parents[1] / "src/model_import_adapters/evie_mlu_specialization.py"
    spec = importlib.util.spec_from_file_location("evie_contract_fixture", path)
    module = importlib.util.module_from_spec(spec)
    native = torch.Tensor.to
    def placement(value, *args, **kwargs):
        return value if args and args[0] == "mlu" else native(value, *args, **kwargs)
    with patch.dict(sys.modules, {"transformers": transformer, "transformers.modeling_outputs": outputs}), patch.object(torch.Tensor, "to", placement):
        spec.loader.exec_module(module)
        config = SimpleNamespace(image_token_id=99, video_token_id=98)
        encoder = [SimpleNamespace(auto_model=SimpleNamespace(config=config))]
        features = {"input_ids": torch.tensor([[1, 99, 2]]),
                    "attention_mask": torch.ones(1, 3, dtype=torch.int64),
                    "mm_token_type_ids": torch.tensor([[0, 1, 0]]),
                    "image_grid_thw": torch.tensor([[1, 2, 2]])}
        keys = tuple(features)
        wrapper = module.FixedEvie(encoder, keys, features)
        yield wrapper, features, keys


def test_valid_contract_accepts_changed_text_tokens(contract):
    wrapper, values, keys = contract
    values["input_ids"] = torch.tensor([[3, 99, 4]])
    assert wrapper.validate_inputs(*(values[k] for k in keys))


@pytest.mark.parametrize("kind", ["arity", "shape", "dtype", "grid", "mask", "modality", "placeholder"])
def test_contract_rejects_changed_fixed_inputs(contract, kind):
    wrapper, values, keys = contract
    if kind == "arity":
        args = [values[k] for k in keys][:-1]
    else:
        if kind == "shape": values["input_ids"] = torch.ones(1, 4, dtype=torch.int64)
        if kind == "dtype": values["input_ids"] = values["input_ids"].float()
        if kind == "grid": values["image_grid_thw"] = torch.tensor([[1, 4, 1]])
        if kind == "mask": values["attention_mask"] = torch.tensor([[1, 1, 0]])
        if kind == "modality": values["mm_token_type_ids"] = torch.tensor([[0, 0, 0]])
        if kind == "placeholder": values["input_ids"] = torch.tensor([[99, 1, 2]])
        args = [values[k] for k in keys]
    with pytest.raises(ValueError):
        wrapper.validate_inputs(*args)
