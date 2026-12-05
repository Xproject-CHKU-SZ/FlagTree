"""Preserve the native rounding of static P800 bucket boundaries."""
import math

import torch
from torch._subclasses.fake_tensor import unset_fake_temporarily
from torch.fx.experimental.const_fold import get_unique_attr_name_in_module


def _uses_as_boundaries(user, node):
    if user.op != 'call_function' or 'out' in user.kwargs:
        return False
    if user.target in (torch.bucketize, torch.ops.aten.bucketize.Tensor):
        return user.kwargs.get('boundaries', user.args[1] if len(user.args) > 1 else None) is node
    if user.target in (torch.searchsorted, torch.ops.aten.searchsorted.Tensor):
        return user.kwargs.get('sorted_sequence', user.args[0] if user.args else None) is node
    return False


def preserve_bucket_boundaries(gm):
    """Use the native FP32 values where a one-ULP difference changes an integer bin."""
    regions = []
    for node in tuple(gm.graph.nodes):
        if node.op != 'call_function' or node.target not in (torch.arange, torch.ops.aten.arange.start_step):
            continue
        if node.all_input_nodes or not node.users or not all(_uses_as_boundaries(u, node) for u in node.users):
            continue
        options = dict(node.kwargs)
        if set(options) - {'start', 'end', 'step', 'dtype', 'layout', 'device', 'pin_memory', 'requires_grad'}:
            continue
        if options.get('requires_grad') or options.get('pin_memory') or options.get('layout') not in (None, torch.strided):
            continue
        if len(node.args) > 3 or any(type(x) not in (int, float) for x in node.args):
            continue
        scalars = [v for k, v in options.items() if k in ('start', 'end', 'step')]
        if any(type(x) not in (int, float) for x in scalars):
            continue
        if not any(type(x) is float and not x.is_integer() for x in (*node.args, *scalars)):
            continue
        meta = node.meta.get('example_value', node.meta.get('val'))
        if not isinstance(meta, torch.Tensor) or meta.device.type != 'cuda' or meta.dtype != torch.float32:
            continue
        if any(type(size) is not int for size in meta.shape):
            continue
        start = options.get('start', node.args[0] if len(node.args) >= 2 else 0)
        step = options.get('step', node.args[2] if len(node.args) >= 3 else 1)
        mantissa, exponent = math.frexp(step)
        # i * step + step is exact for this normal binary grid, including the
        # final index conversion. No threshold needs to be materialized.
        if (start == step and abs(mantissa) == 0.5 and -125 <= exponent <= 104
                and meta.numel() <= 2**24):
            continue
        # All consumers read the table as thresholds. No caller observes its
        # storage identity. The graph guards the scalar constants and device.
        options.update(device=meta.device, dtype=meta.dtype)
        with unset_fake_temporarily(), torch.no_grad():
            values = node.target(*node.args, **options)
        name = get_unique_attr_name_in_module(gm, '_p800_bucket_boundaries')
        gm.register_buffer(name, values, persistent=False)
        with gm.graph.inserting_before(node):
            table = gm.graph.get_attr(name)
        table.meta = node.meta.copy()
        regions.append(dict(kind='native_float_range_boundaries', node=node.name, elements=values.numel()))
        node.replace_all_uses_with(table)
        gm.graph.erase_node(node)
    if regions:
        gm.graph.lint()
        gm.recompile()
    return regions
