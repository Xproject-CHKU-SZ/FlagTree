"""Expose the unmodified inference SDPA call as a shape-aware, opaque operator."""
import functools
from typing import Optional

import torch
from torch.nn import functional as F


_native = F.scaled_dot_product_attention
_calls = 0


@torch.library.custom_op("kl3_f06::vendor_sdpa", mutates_args=())
def _attention(query: torch.Tensor, key: torch.Tensor, value: torch.Tensor,
               attn_mask: Optional[torch.Tensor], dropout_p: float, is_causal: bool,
               scale: Optional[float], enable_gqa: bool) -> torch.Tensor:
    global _calls
    options = {}
    if scale is not None:
        options["scale"] = scale
    if enable_gqa:
        options["enable_gqa"] = True
    result = _native(query, key, value, attn_mask, dropout_p, is_causal, **options)
    _calls += 1
    # Offer a layout for adjacent head merges. Keep the logical B,H,T,D
    # shape but make its B,T,H,D view dense for both flash and math SDPA.
    return result.transpose(1, 2).contiguous().transpose(1, 2)


@_attention.register_fake
def _fake(query, key, value, attn_mask, dropout_p, is_causal, scale, enable_gqa):
    b, h, t, _ = query.shape
    return query.new_empty((b, t, h, value.shape[-1])).transpose(1, 2)


def _inference(query, key, value, attn_mask=None, dropout_p=0.0, is_causal=False,
               *, scale=None, enable_gqa=False):
    # Leave unsupported contracts at the original native operator. Applicability
    # is independent of the publisher, module class or checkpoint.
    if (query.ndim != 4 or key.ndim != 4 or value.ndim != 4 or
            query.shape[:2] != key.shape[:2] or query.shape[:2] != value.shape[:2]
            or dropout_p != 0.0 or enable_gqa or torch.is_grad_enabled()):
        return _native(query,key,value,attn_mask,dropout_p,is_causal,scale=scale,enable_gqa=enable_gqa)
    return _attention(query, key, value, attn_mask, dropout_p, is_causal, scale, enable_gqa)


def bind_attention(invoke, stats):
    stats.update(sdpa="native SDPA in a symbolic F06 graph", sdpa_calls=0)

    @functools.wraps(invoke)
    def run(*args, **kwargs):
        if F.scaled_dot_product_attention is not _native:
            raise RuntimeError("An attention binding is already active")
        before = _calls
        F.scaled_dot_product_attention = _inference
        try:
            return invoke(*args, **kwargs)
        finally:
            F.scaled_dot_product_attention = _native
            stats["sdpa_calls"] += _calls - before
    return run
