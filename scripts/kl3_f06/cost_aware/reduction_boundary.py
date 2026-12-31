"""Restrict fusion around recurrent inverse RMS factors and inference SDPA.

Keep the exact pow and reduction order on the originating device. Opaque
boundaries prevent the scheduler from expanding an inverse power across the
feature dimension or cloning a softmax and its mask into several reductions.
"""
import copy
import math
import operator

import torch
from torch import Tensor
from torch.fx import GraphModule, Node


@torch.library.custom_op("kl3_f06::row_rms", mutates_args=())
def row_rms(x: Tensor, eps: float) -> Tensor:
    mean = x.pow(2).mean(-1, keepdim=True)
    return (x * torch.pow(mean + eps, -0.5)).contiguous()


@row_rms.register_fake
def _fake_row(x, eps):
    return torch.empty_like(x, memory_format=torch.contiguous_format)


@torch.library.custom_op("kl3_f06::attention", mutates_args=())
def attention(q: Tensor, k: Tensor, v: Tensor, mask: Tensor | None, causal: bool,
              scale: float | None, grouped: bool) -> Tensor:
    return torch.nn.functional.scaled_dot_product_attention(
        q, k, v, attn_mask=mask, dropout_p=0.0, is_causal=causal,
        scale=scale, enable_gqa=grouped).contiguous()


@attention.register_fake
def _fake_attention(q, k, v, mask, causal, scale, grouped):
    batch = torch.broadcast_shapes(q.shape[:-3], k.shape[:-3], v.shape[:-3])
    heads = q.size(-3) if grouped else torch.broadcast_shapes(
        q.shape[-3:-2], k.shape[-3:-2], v.shape[-3:-2])[0]
    return q.new_empty((*batch, heads, q.size(-2), v.size(-1)))


@torch.library.custom_op("kl3_f06::last_softmax", mutates_args=())
def last_softmax(x: Tensor, dtype: torch.dtype | None) -> Tensor:
    return torch.softmax(x, dim=-1, dtype=dtype)


@last_softmax.register_fake
def _fake_softmax(x, dtype):
    return x.new_empty(x.shape, dtype=dtype if dtype is not None else x.dtype)


def _is(n, *targets):
    return isinstance(n, Node) and n.op in ("call_method", "call_function") and n.target in targets


def _pow(n, exponent):
    return (_is(n, operator.pow, torch.pow, "pow", torch.ops.aten.pow.Tensor_Scalar)
            and len(n.args) == 2 and not n.kwargs
            and type(n.args[1]) in (int, float) and n.args[1] == exponent)


def _rms(n):
    if not _is(n, operator.mul, torch.mul, "mul", torch.ops.aten.mul.Tensor) or len(n.args) != 2 or n.kwargs:
        return
    x, power = n.args
    if not _pow(power, -0.5):
        return
    shifted = power.args[0]
    if not _is(shifted, operator.add, torch.add, "add", torch.ops.aten.add.Tensor):
        return
    if len(shifted.args) != 2 or shifted.kwargs:
        return
    mean, eps = shifted.args
    if type(eps) is not float or not math.isfinite(eps) or eps <= 0:
        return
    if not _is(mean, torch.mean, "mean", torch.ops.aten.mean.dim):
        return
    if len(mean.args) not in (1, 2, 3) or set(mean.kwargs) - {"dim", "keepdim"}:
        return
    dim = mean.args[1] if len(mean.args) >= 2 else mean.kwargs.get("dim")
    keep = mean.args[2] if len(mean.args) == 3 else mean.kwargs.get("keepdim")
    if isinstance(dim, (tuple, list)) and len(dim) == 1:
        dim = dim[0]
    square = mean.args[0]
    if type(dim) is not int or dim != -1 or keep is not True or not _pow(square, 2) or square.args[0] is not x:
        return
    if not isinstance(x, Node) or not isinstance(x.meta.get("example_value"), Tensor):
        return
    sample = x.meta["example_value"]
    if sample.dtype != torch.float32 or sample.ndim < 2 or sample.layout != torch.strided:
        return
    # Only rewrite a private, single-use producer chain. No operation moves
    # across a mutation of the normalization input.
    chain = [square, mean, shifted, power]
    if any(len(u.users) != 1 or u.next is not v for u, v in zip(chain, chain[1:] + [n])):
        return
    return x, eps, chain


def _sdpa(n):
    if not _is(n, torch.nn.functional.scaled_dot_product_attention,
               torch.ops.aten.scaled_dot_product_attention.default):
        return
    names = ("query", "key", "value", "attn_mask", "dropout_p", "is_causal")
    if len(n.args) > len(names) or set(n.kwargs).intersection(names[:len(n.args)]):
        return
    p = dict(zip(names, n.args), **n.kwargs)
    if set(p) - set(names) - {"scale", "enable_gqa"} or not set(names[:3]) <= set(p):
        return
    dropout = p.get("dropout_p", 0.)
    causal, group = p.get("is_causal", False), p.get("enable_gqa", False)
    scale, mask = p.get("scale"), p.get("attn_mask")
    if type(dropout) not in (int, float) or dropout != 0.0 or type(causal) != bool or type(group) != bool:
        return
    if scale is not None and (type(scale) not in (int, float) or not math.isfinite(scale)):
        return
    if not all(isinstance(p[k], Node) for k in names[:3]):
        return
    q, k, v = (p[nm] for nm in names[:3])
    samples = [x.meta.get("example_value") for x in (q, k, v)]
    if not all(isinstance(x, Tensor) and x.ndim == 4 and x.layout == torch.strided for x in samples):
        return
    if mask is not None and not isinstance(mask, Node):
        return
    return q, k, v, mask, causal, scale, group


def _softmax(n):
    if not _is(n, torch.softmax, "softmax", torch.ops.aten.softmax.int, torch.nn.functional.softmax):
        return
    # F.softmax has _stacklevel in the third position, unlike torch.softmax.
    if n.target is torch.nn.functional.softmax and len(n.args) > 2:
        return
    if len(n.args) not in (1, 2, 3) or set(n.kwargs) - {"dim", "dtype"}:
        return
    x = n.args[0]
    dim = n.args[1] if len(n.args) > 1 else n.kwargs.get("dim")
    dtype = n.args[2] if len(n.args) > 2 else n.kwargs.get("dtype")
    if not isinstance(x, Node) or type(dim) != int or dim != -1:
        return
    sample = x.meta.get("example_value")
    if not isinstance(sample, Tensor) or sample.ndim != 4 or sample.layout != torch.strided:
        return
    if dtype is not None and not isinstance(dtype, torch.dtype):
        return
    return x, dtype


def partition(graph, stats, *, require_repeated=True):
    """An optional candidate. The caller compares it with unchanged lowering."""
    module = GraphModule(graph, copy.deepcopy(graph.graph))
    g = module.graph
    norms = [(n, r) for n in g.nodes if (r := _rms(n)) is not None]
    attn = [(n, args) for n in g.nodes if (args := _sdpa(n)) is not None]
    soft = [(n, args) for n in g.nodes if (args := _softmax(n)) is not None]
    stats.update(norms=0, attention=0, softmax=0, matches=len(norms), sdpa=len(attn))
    if require_repeated and max(len(norms), len(attn), len(soft)) < 2:
        return graph
    for n, (x, eps, chain) in norms:
        n.op = "call_function"
        n.target = row_rms._opoverload
        n.args = (x, eps)
        for part in reversed(chain):
            g.erase_node(part)
        stats["norms"] += 1
    for n, args in attn:
        n.target = attention._opoverload
        n.args, n.kwargs = args, {}
        stats["attention"] += 1
    for n, args in soft:
        n.op = "call_function"
        n.target = last_softmax._opoverload
        n.args, n.kwargs = args, {}
        stats["softmax"] += 1
    g.lint()
    module.recompile()
    return module
