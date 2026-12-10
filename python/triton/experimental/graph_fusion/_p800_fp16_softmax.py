"""A native softmax boundary offered alongside fused FP16 Inductor kernels.

The graph's input and output dtypes, dimension and rounding boundary are kept.
This is a candidate, never a precision-check exemption or a model-name rule.
"""
import torch
from torch._inductor.lowering import fallback_handler, register_lowering


@torch.library.custom_op('flagtree_p800::vendor_fp16_softmax', mutates_args=())
def _op(x: torch.Tensor, dim: int) -> torch.Tensor:
    return torch.softmax(x, dim)


@_op.register_fake
def _fake(x, dim):
    return torch.empty_like(x, memory_format=torch.contiguous_format)


@register_lowering(torch.ops.flagtree_p800.vendor_fp16_softmax.default, type_promotion_kind=None)
def _lower(x, dim):
    return fallback_handler(torch.ops.aten._softmax.default, add_to_fallback_set=False)(x, dim, False)


def sites(gm):
    from ._model_inductor import _value
    from ._p800_softmax_schema import softmax_args
    for node in gm.graph.nodes:
        args = softmax_args(node)
        if args is None:
            continue
        value, dim = args
        tensor = _value(value)
        if (isinstance(tensor, torch.Tensor) and tensor.dtype == torch.float16
                and tensor.ndim > 0 and -tensor.ndim <= dim < tensor.ndim):
            yield node, value, dim


def preserve(gm):
    records = []
    for node, value, dim in list(sites(gm)):
        node.op = 'call_function'
        node.target = torch.ops.flagtree_p800.vendor_fp16_softmax.default
        node.args = (value, dim)
        node.kwargs = {}
        records.append(dict(kind='vendor_fp16_softmax', node=node.name, dim=dim))
    if records:
        gm.graph.lint()
        gm.recompile()
    return records
