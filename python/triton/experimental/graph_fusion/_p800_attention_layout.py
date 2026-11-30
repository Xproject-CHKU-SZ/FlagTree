"""Preserve native FP32 score arithmetic and dense head transposes on the P800."""
import math
import operator
from typing import Optional

import torch
import torch.nn.functional as F
from torch._inductor.lowering import fallback_handler, register_lowering

from ._model_inductor import _is_call, _value


@torch.library.custom_op('flagtree_p800::model_attention_probs', mutates_args=())
def _probs(scores: torch.Tensor, divisor: float, mask: torch.Tensor,
           bias: Optional[torch.Tensor]) -> torch.Tensor:
    scaled = scores / divisor
    if bias is not None:
        scaled = scaled + bias
    return torch.softmax(scaled + mask, dim=-1)


@_probs.register_fake
def _fake_probs(scores, divisor, mask, bias):
    return torch.empty_like(scores, memory_format=torch.contiguous_format)


@register_lowering(torch.ops.flagtree_p800.model_attention_probs.default, type_promotion_kind=None)
def _lower_probs(scores, divisor, mask, bias=None):
    def native(op, *args):
        return fallback_handler(op, add_to_fallback_set=False)(*args)
    scaled = native(torch.ops.aten.div.Scalar, scores, divisor)
    if bias is not None:
        scaled = native(torch.ops.aten.add.Tensor, scaled, bias)
    masked = native(torch.ops.aten.add.Tensor, scaled, mask)
    return native(torch.ops.aten.softmax.int, masked, -1)


def _fp32(node):
    v = _value(node)
    if (not isinstance(v, torch.Tensor) or v.device.type != 'cuda' or v.dtype != torch.float32
            or v.layout != torch.strided or any(type(s) is not int for s in (*v.shape, *v.stride()))
            or any(s <= 0 for s in v.shape) or any(s < 0 for s in v.stride())
            or v.numel() > 2**31 - 1):
        return None
    return v


def _dense_permutation(node):
    from torch._prims_common import is_non_overlapping_and_dense
    v = _fp32(node)
    if (v is None or v.ndim != 4 or min(v.shape) <= 1 or v.is_contiguous()
            or not is_non_overlapping_and_dense(v)):
        return None
    return tuple(sorted(range(4), key=v.stride().__getitem__, reverse=True))


def _matmul(n):
    return _is_call(n, (torch.matmul, torch.ops.aten.matmul.default, operator.matmul)) and len(n.args)==2 and not n.kwargs


def _scores(node):
    if not _is_call(node, (F.softmax, torch.softmax)):
        return None
    allowed = {'dim', 'dtype', '_stacklevel'} if node.target is F.softmax else {'dim', 'dtype'}
    if (len(node.args) not in (1, 2) or node.kwargs.keys() - allowed or node.kwargs.get('dtype') is not None
            or node.kwargs.get('dim', node.args[1] if len(node.args)==2 else None) not in (-1, 3)):
        return None
    expr = node.args[0]
    terms, chain = [], []
    while _is_call(expr, (operator.add, operator.iadd, torch.add, torch.ops.aten.add.Tensor)):
        if len(expr.args)!=2 or expr.kwargs or len(expr.users)!=1 or len(terms)==2:
            return None
        chain.append(expr)
        terms.append(expr.args[1])
        expr = expr.args[0]
    if (not terms or not _is_call(expr, (operator.truediv, torch.div, torch.ops.aten.div.Scalar))
            or len(expr.args)!=2 or expr.kwargs or len(expr.users)!=1):
        return None
    source, divisor = expr.args
    if not _matmul(source) or type(divisor) not in (float, int) or not math.isfinite(divisor) or divisor==0:
        return None
    v = _fp32(source)
    if v is None or v.ndim!=4 or not v.is_contiguous() or v.size(-1)<2:
        return None
    for term in terms:
        a = _fp32(term)
        if (a is None or a.ndim > 4 or a.device != v.device
                or any(i not in (1,j) for i,j in zip(reversed(a.shape),reversed(v.shape)))):
            return None
    return source, float(divisor), terms, [*chain, expr]


def rewrite(gm, preserve=()):
    records = []
    for soft in list(gm.graph.nodes):
        if soft.name in preserve:
            continue
        match = _scores(soft)
        if match is None:
            continue
        qk, divisor, terms, dead = match
        soft.target = torch.ops.flagtree_p800.model_attention_probs.default
        soft.args = (qk, divisor, terms[0], terms[1] if len(terms)==2 else None)
        soft.kwargs = {}
        for n in dead:
            gm.graph.erase_node(n)
        records.append(dict(kind='native_attention_scores', node=soft.name, shape=list(_value(qk).shape),
                            divisor=divisor, additive_terms=len(terms)))

        # A rank-four matmul internally flattens batch and heads for BMM. A
        # dense head permutation with these strides must copy when flattened.
        pv = []
        for user in soft.users:
            if _matmul(user) and user.args[0] is soft:
                pv.append(user)
            elif _is_call(user, (F.dropout, torch.dropout, torch.ops.aten.dropout.default)):
                pv.extend(n for n in user.users if _matmul(n) and n.args[0] is user)
        for op, index, role in [(qk, 0, 'q'), (qk, 1, 'k'), *((n, 1, 'v') for n in pv)]:
            arg = op.args[index]
            order = _dense_permutation(arg)
            v, peer = _fp32(arg), _fp32(op.args[1-index])
            if (order not in ((0,2,1,3), (0,3,1,2)) or peer is None or peer.ndim!=4
                    or v.shape[:2]!=peer.shape[:2] or v.stride(0)==v.size(1)*v.stride(1)):
                continue
            with gm.graph.inserting_before(op):
                packed = gm.graph.call_function(torch.ops.flagtree_p800.model_contiguous.default,(arg,))
            packed.meta['example_value'] = v.new_empty(v.shape)
            op.update_arg(index, packed)
            records.append(dict(kind='native_attention_layout', node=packed.name, operand=role,
                                shape=list(v.shape), stride=list(v.stride())))
        for product in pv:
            for perm in product.users:
                if _dense_permutation(perm)!=(0,2,1,3):
                    continue
                for dest in perm.users:
                    if dest.op=='call_method' and dest.target=='contiguous' and dest.args==(perm,) and not dest.kwargs:
                        dest.op, dest.target = 'call_function', torch.ops.flagtree_p800.model_contiguous.default
                        v = _value(perm)
                        records.append(dict(kind='native_attention_layout', node=dest.name, operand='context',
                                            shape=list(v.shape),stride=list(v.stride())))
    if records:
        gm.graph.lint()
        gm.recompile()
    return records
