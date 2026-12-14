"""Inference candidates for monotone pointwise work feeding a value-only maximum."""
import operator
from functools import wraps
from math import prod

import torch
from torch.fx import Node
from torch.fx.node import map_arg
from torch._subclasses.fake_tensor import FakeTensor

aten = torch.ops.aten
CANDIDATES = ("postmax", "tiled-postmax")


def _call(node, target):
    return isinstance(node, Node) and node.op == 'call_function' and node.target == target


def _emit(graph, target, *args):
    node = graph.call_function(target, args)
    fake_args = map_arg(args, lambda source: source.meta['val'])
    node.meta['val'] = target(*fake_args)
    return node


def _batch_tiles(product, shape, axis, budget):
    # Partition an independent output axis. Never split the reduction or reassociate it.
    if axis == 0 or not _call(product, aten.mul.Tensor) or len(product.users) != 1:
        return None
    operands = product.args
    if len(operands) != 2 or product.kwargs:
        return None
    for arg in operands:
        value = arg.meta.get('val') if isinstance(arg, Node) else None
        if not isinstance(value, FakeTensor) or value.ndim != len(shape):
            return None
        if any(type(v) is not int for v in value.shape) or value.shape[0] not in (1, shape[0]):
            return None
    row_bytes = prod(shape[1:]) * product.meta['val'].element_size()
    width = max(1, budget // row_bytes)
    return width if width < shape[0] else None


def rewrite(gm, candidate, *, tile_bytes=128 << 20, targets=None):
    """Rewrite functional ATen IR; report each actual match for measurement."""
    if candidate not in CANDIDATES or tile_bytes <= 0:
        raise ValueError("Unknown reduction candidate or invalid tile budget")
    graph = gm.graph
    records = []
    maxima = [node for node in graph.nodes if _call(node, aten.max.dim)]
    for ordinal, maximum in enumerate(maxima):
        if maximum.kwargs:
            continue
        unused_indices = [u for u in maximum.users if _call(u, operator.getitem)
                          and u.args == (maximum, 1) and not u.users]
        live = [u for u in maximum.users if u not in unused_indices]
        if len(live) != 1:
            continue
        values = live[0]
        if not _call(values, operator.getitem) or values.args != (maximum, 0):
            continue
        tail, dim, *keep = maximum.args
        logs = []
        while _call(tail, aten.log1p.default) and len(tail.users) == 1:
            logs.append(tail)
            tail = tail.args[0]
        # log1p is monotone on the output of ReLU. Keep ReLU and the original
        # max.dim primitive, including masking, NaN handling and signed zeros.
        if not logs or not _call(tail, aten.relu.default):
            continue
        val = tail.meta.get('val')
        if not isinstance(val, FakeTensor) or val.dtype != torch.float32 or val.layout != torch.strided:
            continue
        if type(dim) is not int or not val.ndim or any(type(n) is not int or n <= 0 for n in val.shape):
            continue
        axis = dim % val.ndim
        if targets is not None and (ordinal, tuple(val.shape), axis) not in targets:
            continue
        if val.shape[axis] <= 1:
            continue
        product = tail.args[0]
        width = None
        if candidate == 'tiled-postmax':
            if len(tail.users) != 1:
                continue
            width = _batch_tiles(product, val.shape, axis, tile_bytes)
            if width is None:
                continue
        with graph.inserting_before(maximum):
            def reduced(x):
                pair = _emit(graph, aten.max.dim, x, dim, *keep)
                return _emit(graph, operator.getitem, pair, 0)

            if width is None:
                result = reduced(tail)
            else:
                pieces = []
                for start in range(0, val.shape[0], width):
                    stop = min(start + width, val.shape[0])
                    operands = [arg if arg.meta['val'].shape[0] == 1 else
                                _emit(graph, aten.slice.Tensor, arg, 0, start, stop) for arg in product.args]
                    pieces.append(reduced(_emit(graph, aten.relu.default, _emit(graph, aten.mul.Tensor, *operands))))
                result = _emit(graph, aten.cat.default, pieces, 0)
            for _ in logs:
                result = _emit(graph, aten.log1p.default, result)
        values.replace_all_uses_with(result)
        records.append(dict(input_shape=list(val.shape), axis=axis, log_count=len(logs),
                            log_input_before=val.numel(), log_input_after=result.meta['val'].numel(),
                            batch_tile=width))
        for old in (values, *unused_indices, maximum, *logs, tail, product):
            if isinstance(old, Node) and old.op == 'call_function' and not old.users and old is not result:
                # Only remove known private pure producers, never an arbitrary input to ReLU.
                if old is not product or (width is not None and _call(product, aten.mul.Tensor)):
                    graph.erase_node(old)
    if records:
        graph.lint()
        gm.recompile()
    return records


def with_reduction_candidate(inner, candidate, observe=None):
    def compile_inner(gm, inputs, **kwargs):
        if kwargs.get('is_inference') and not kwargs.get('is_backward'):
            matches = rewrite(gm, candidate)
            if matches and observe is not None:
                observe(matches)
        return inner(gm, inputs, **kwargs)
    return compile_inner


def with_candidate_cache_key(compile_graph, candidate):
    """The AOT cache sees the original graph before the inner rewrite."""
    from torch.compiler import config

    @wraps(compile_graph)
    def compile_with_key(*args, **kwargs):
        tag = f'{config.cache_key_tag}:log1p-max-v1:{candidate}'
        with config.patch(cache_key_tag=tag):
            return compile_graph(*args, **kwargs)
    return compile_with_key
