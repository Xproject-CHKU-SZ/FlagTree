"""Optional XMLIR inference lowering for contiguous weighted FP32 RMS regions."""
import operator

import torch
from torch.fx import Node

from reduction_boundary import _rms


def weighted(x, eps, weight):
    # This is an inference-only route. Keep the stat and output private, as
    # required by the torch_xmlir forward ABI. Never use an aliased return.
    if torch.is_grad_enabled() or not x.is_cuda or not x.is_contiguous() or not weight.is_contiguous():
        raise ValueError("expected a dense P800 inference region")
    if x.dtype != torch.float32 or x.dtype != weight.dtype or weight.shape != x.shape[-1:]:
        raise ValueError("expected an FP32 vector scale along the final dimension")
    output = torch.empty_like(x)
    stats = x.new_empty((*x.shape[:-1], 1))
    torch.ops.custom_ops.rms_layer_norm(x, eps, False, weight, y=output, rstd=stats)
    return output


def _scaled(n):
    match = _rms(n)
    if match is None or len(n.users) != 1:
        return
    x, eps, chain = match
    end = next(iter(n.users))
    if end.op != "call_function" or end.target not in (operator.mul, torch.mul, torch.ops.aten.mul.Tensor):
        return
    if end.kwargs or len(end.args) != 2 or end.args[0] is not n:
        return
    w = end.args[1]
    if not isinstance(w, Node):
        return
    # Only a pure weight cast may occur before the scaling multiply.
    if n.next is not end and not (n.next is w and w.next is end and w.op == "call_method"
                                   and w.target == "float" and len(w.args) == 1 and not w.kwargs):
        return
    scale = w.meta.get("example_value")
    sample = x.meta["example_value"]
    if not isinstance(scale, torch.Tensor) or scale.dtype != torch.float32 or scale.ndim != 1:
        return
    width = sample.size(-1)
    if type(width) is not int or type(scale.size(0)) is not int or width != scale.size(0):
        return
    if not sample.is_contiguous() or not scale.is_contiguous() or width <= 0 or width % 32:
        return
    return end, x, eps, w, chain + [n]


def fuse_weighted(graph):
    matches = [p for n in graph.nodes if (p := _scaled(n)) is not None]
    for end, x, eps, w, chain in matches:
        end.target = weighted
        end.args = x, eps, w
        for part in reversed(chain):
            graph.erase_node(part)
    return len(matches)
