"""Shared argument and output contracts for whole-region replacements."""
import operator

import torch
from ._patterns import _bind


def only_result(gm):
    """One tensor or a singleton wrapper. Never discard metadata or duplicate aliases."""
    out = next((n for n in gm.graph.nodes if n.op == 'output'), None)
    if out is None or len(out.args) != 1:
        return frozenset()
    value = out.args[0]
    if isinstance(value, (list, tuple)) and len(value) == 1:
        value = value[0]
    return frozenset((value,)) if isinstance(value, torch.fx.Node) else frozenset()


def arguments(nodes, tensors, count):
    """Return ordered graph inputs only when the kernel covers every operation."""
    inputs = tuple(n for n in nodes if n.op == 'placeholder')
    if len(inputs) != len(tensors) or len(nodes) != len(inputs) + count:
        return ()
    if any(n.op not in ('call_method', 'call_function', 'placeholder') for n in nodes):
        return ()
    return inputs


def product_of(node, inputs):
    if len(inputs) != 2 or node is None:
        return False
    if node.op == 'call_function' and node.target == operator.mul:
        return len(node.args) == 2 and not node.kwargs and set(node.args) == set(inputs)
    if node.op == 'call_function' and node.target in (torch.mul, torch.multiply):
        names = ('input', 'other', 'out')
    elif ((node.op == 'call_method' and node.target in ('mul', 'multiply'))
          or (node.op == 'call_function' and node.target is torch.ops.aten.mul.Tensor)):
        names = ('self', 'other')
    else:
        return False
    if len(node.args) > 2:
        return False
    bound = _bind(node, names, {'out': None})
    return bool(bound and bound['out'] is None and all(isinstance(bound[name], torch.fx.Node) for name in names[:2])
                and {bound[names[0]], bound['other']} == set(inputs))
