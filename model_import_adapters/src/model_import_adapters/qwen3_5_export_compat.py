"""Qwen3.5 在独立导出进程中的数值兼容层。

固定张量求解分支，并使用 Core ATen 的激活计算顺序，保留权重 dtype。
调用方必须单列 stock eager 差异，并另行通过完整任务评分。上下文会临时
修改 Qwen3.5 的模块级查表，因此只适用于独立的模型导出进程。
"""
from __future__ import annotations

import inspect
import types
from contextlib import contextmanager
from typing import Any, Iterator

import torch
from torch import nn


def core_silu(value: torch.Tensor) -> torch.Tensor:
    """按分解规则使用 FP32 中间值，低精度结果只舍入一次。"""
    work = value.float() if value.dtype in (torch.bfloat16, torch.float16) else value
    return (work * torch.sigmoid(work)).to(value.dtype)


def core_softplus(value: torch.Tensor, beta: float = 1, threshold: float = 20) -> torch.Tensor:
    work = value.float() if value.dtype in (torch.bfloat16, torch.float16) else value
    scaled = work * beta
    result = torch.where(scaled > threshold, work, torch.log1p(torch.exp(scaled)) / beta)
    return result.to(value.dtype)


class CoreSiLU(nn.Module):
    def forward(self, value: torch.Tensor) -> torch.Tensor:
        return core_silu(value)


class _ActivationMap:
    def __init__(self, original: Any):
        self.original = original

    def __getitem__(self, name: str) -> Any:
        return core_silu if name == "silu" else self.original[name]


class _FunctionalOps:
    def __init__(self, original: Any):
        self.original = original

    def __getattr__(self, name: str) -> Any:
        return core_softplus if name == "softplus" else getattr(self.original, name)


@contextmanager
def canonical_qwen_export(model: nn.Module) -> Iterator[dict[str, Any]]:
    """在隔离进程内对齐参考与导出语义，并在正常或异常退出时恢复修改。

    不修改依赖文件、权重或 torch.export 本身。只适用于已选用 PyTorch
    gated-delta 参考实现的 Qwen3.5；未声明通用模型或视觉动态 Shape 支持。
    """
    import transformers.models.qwen3_5.modeling_qwen3_5 as qwen

    original_map = qwen.ACT2FN
    original_flag = qwen.is_torchdynamo_exporting
    restored: list[tuple[nn.Module, str, Any, bool]] = []
    try:
        qwen.ACT2FN = _ActivationMap(original_map)
        qwen.is_torchdynamo_exporting = lambda: True
        for module in model.modules():
            if type(module).__name__ == "Qwen3_5MLP":
                restored.append((module, "act_fn", module.act_fn, True))
                module.act_fn = CoreSiLU()
            if type(module).__name__ == "Qwen3_5GatedDeltaNet":
                original = module.forward
                function = inspect.unwrap(original.__func__)
                namespace = dict(function.__globals__)
                if "F" not in namespace:
                    raise RuntimeError("Qwen3.5 forward 的实现与此导出适配不兼容")
                namespace["F"] = _FunctionalOps(namespace["F"])
                namespace["ACT2FN"] = qwen.ACT2FN
                replacement = types.FunctionType(
                    function.__code__, namespace, function.__name__,
                    function.__defaults__, function.__closure__,
                )
                replacement.__kwdefaults__ = function.__kwdefaults__
                restored.append((module, "forward", original, "forward" in module.__dict__))
                module.forward = types.MethodType(replacement, module)
        yield {
            "solver": "export-compatible tensor substitution",
            "silu": "FP32 opmath sigmoid/multiply",
            "softplus": "FP32 opmath log1p/exp with original beta/threshold",
            "weight_dtype_changed": False,
        }
    finally:
        for module, name, value, had_instance in reversed(restored):
            if had_instance:
                setattr(module, name, value)
            else:
                delattr(module, name)
        qwen.ACT2FN = original_map
        qwen.is_torchdynamo_exporting = original_flag


class ExplicitQwenSentenceEmbedding(nn.Module):
    """显式输入位置并关闭 KV cache，返回原 SentenceTransformer 句向量。"""

    def __init__(self, model: nn.Module):
        super().__init__()
        self.model = model

    def forward(self, input_ids, attention_mask, position_ids):
        features = {
            "input_ids": input_ids,
            "attention_mask": attention_mask,
            "position_ids": position_ids,
            "use_cache": False,
        }
        return self.model(features)["sentence_embedding"].float()
