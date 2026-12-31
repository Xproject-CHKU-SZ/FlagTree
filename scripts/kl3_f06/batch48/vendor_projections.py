"""Pack independent affine maps using only the original framework operators."""
from collections import defaultdict
import operator

import torch
from torch import nn
from torch.fx import Node
from torch.nn import functional as F


def value(n):
    if isinstance(n, Node):
        return n.meta.get('example_value', n.meta.get('val'))


def linear_args(n, cpu):
    if n.op != 'call_function' or n.target not in (F.linear, torch.ops.aten.linear.default):
        return
    fields = ('input', 'weight', 'bias')
    if len(n.args) > 3 or set(n.kwargs) - set(fields[len(n.args):]):
        return
    d = dict(zip(fields, n.args), **n.kwargs)
    x, w, b = (d.get(k) for k in fields)
    a, t, o = (value(k) for k in (x, w, b))
    if not all(isinstance(v,torch.Tensor) and (cpu or v.is_cuda) and v.layout == torch.strided
               and v.dtype in (torch.float32,torch.float16) and v.dtype == a.dtype and v.device == a.device
               for v in ((a,t,o) if b is not None else (a,t))):
        return
    if (t.ndim != 2 or a.ndim < 2 or not all(type(k) is int and k > 0 for k in (*t.shape, a.size(-1)))
            or t.size(1) != a.size(-1) or (b is not None and (o.ndim != 1 or type(o.size(0)) is not int
                                                          or o.size(0) != t.size(0)))):
        return
    return x, w, b


class VendorPacked(nn.Module):
    """Combine independent affine maps of one operand, preserving each output's dense layout."""
    def __init__(self):
        super().__init__()
        self.borrow = False
        self.saved = None

    def project(self, x, w, b):
        return F.linear(x, w, b)

    def forward(self, x, params):
        if torch.is_grad_enabled() or torch.is_autocast_enabled(x.device.type):
            raise ValueError('Packed projections are inference-only')
        if any(t.device!=x.device or t.dtype!=x.dtype for t in params if t is not None):
            raise ValueError('Invalid packed operands')
        weights, biases = params[::2], params[1::2]
        # Without version counters we must repack rather than reuse stale weights.
        key = None if any(t is not None and torch.is_inference(t) for t in params) else tuple(
            (id(t),t._version,t.data_ptr(),tuple(t.shape),t.stride())if t is not None else None for t in params)
        if key is None or self.saved is None or self.saved[0] != key:
            w = torch.cat(weights, dim=0)
            b = None if biases[0] is None else torch.cat(biases, dim=0)
            # Hold references to the original parameters to prevent id reuse.
            self.saved = (key, params, w, b, [t.size(0) for t in weights]) if key is not None else None
            sizes = [t.size(0) for t in weights]
        else:
            _, _, w, b, sizes = self.saved
        y = self.project(x, w, b)
        parts = y.split(sizes, dim=-1)
        if self.borrow:
            return parts
        return tuple(z.clone(memory_format=torch.contiguous_format) for z in parts)


def sibling_groups(nodes, cpu):
    # Moving a read across a stateful write can change the original program.
    # Keep sibling batching out of such graphs, including custom mutating ops.
    def write(n):
        target = n.target
        return (getattr(getattr(target,'_schema',None),'is_mutable',False)
                or (n.op in ('call_method','call_function') and
                    str(getattr(target, '__name__',target)).rstrip('.').endswith('_') and
                    not str(getattr(target, '__name__',target)).endswith('__'))
                or n.kwargs.get('inplace') is True or 'out' in n.kwargs)
    if any(write(n) for n in nodes):
        return
    siblings = defaultdict(list)
    for n in nodes:
        args = linear_args(n,cpu)
        if not args:
            continue
        x,w,b = args
        if w.op in ('placeholder','get_attr') and (b is None or b.op in ('placeholder','get_attr')):
            siblings[x,b is None].append(n)
    order = {n:i for i,n in enumerate(nodes)}
    for group in siblings.values():
        if len(group)<2:
            continue
        if any(order[t] >= order[group[0]] for n in group for t in linear_args(n,cpu)[1:] if t is not None):
            continue
        size = sum(value(linear_args(n,cpu)[1]).numel()*value(linear_args(n,cpu)[1]).element_size() for n in group)
        if size <= 128*1024**2:
            yield group, size


def combine(mod, nodes, args, label, packed):
    graph = mod.graph
    mod.add_module(label,packed)
    params=tuple(t for _,w,b in args for t in (w,b))
    with graph.inserting_before(nodes[0]):
        block=graph.call_module(label,(args[0][0],params))
        for pos,n in enumerate(nodes):
            out=graph.call_function(operator.getitem,(block,pos))
            out.meta=dict(n.meta)
            n.replace_all_uses_with(out)
    for n in nodes:
        graph.erase_node(n)
