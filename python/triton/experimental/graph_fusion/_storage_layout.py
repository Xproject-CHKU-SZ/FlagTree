"""Propagate a private copy's required layout back to a flexible producer."""
from functools import lru_cache

import torch
from torch.fx.experimental.proxy_tensor import make_fx

from ._model_inductor import _value

aten = torch.ops.aten
_bodies = {}
_writers = {}


def transparent_op(name):
    """Register a pure tensor body whose decomposition describes its device computation."""
    def define(fn):
        op = torch.library.custom_op(name, mutates_args=())(fn)
        _bodies[op._opoverload] = fn
        return op
    return define


def writable_strides(target, argument, unit_axes):
    """Declare a fresh output written directly with the supplied strides."""
    index = next(i for i, arg in enumerate(target._schema.arguments) if arg.name == argument)
    _writers[target] = (argument, index, tuple(unit_axes))


def _desc(tensor):
    if (isinstance(tensor, torch.Tensor) and tensor.layout == torch.strided
            and not tensor.is_neg() and not tensor.is_conj()
            and all(type(i) is int and i > 0 for i in tensor.shape)
            and all(type(i) is int and i >= 0 for i in tensor.stride())
            and type(tensor.storage_offset()) is int and tensor.storage_offset() == 0):
        return tuple(tensor.shape), tuple(tensor.stride()), tensor.dtype, tensor.device, tensor.requires_grad


def _trace(body, args, index, dense):
    tensors = [torch.empty_strided(a[0], a[1], dtype=a[2], device=a[3], requires_grad=a[4])
               if isinstance(a, tuple) else a for a in args]
    if dense:
        tensors[index] = torch.empty_like(tensors[index], memory_format=torch.contiguous_format,
                                          requires_grad=tensors[index].requires_grad)
    traced = make_fx(body)(*tensors)
    placeholders = [n for n in traced.graph.nodes if n.op == 'placeholder']
    root = placeholders[index]
    symbols = {n: ('arg', i) for i, n in enumerate(placeholders)}
    layouts = {n: _desc(n.meta.get('val')) for n in placeholders}
    prefix = {root}
    aliases = set(placeholders)
    copies = 0

    def bind(node):
        return symbols[node], layouts[node]

    for node in traced.graph.nodes:
        if node.op == 'placeholder':
            continue
        if node.op == 'output':
            out = node.args[0]
            if isinstance(out, torch.fx.Node) and out not in aliases:
                return bind(out), copies
            return None
        if node.op != 'call_function' or not node.args:
            return None
        layout = _desc(node.meta.get('val'))
        schema = getattr(node.target, '_schema', None)
        if (layout is None or not schema or schema.is_mutable or not node.users
                or schema.name.split('::')[0] not in ('aten', 'prims')
                or torch.Tag.nondeterministic_seeded in node.target.tags):
            return None
        layouts[node] = layout
        aliases_input = any(r.alias_info for r in schema.returns) or node.target == aten._unsafe_view.default
        if aliases_input and any(a in aliases for a in node.all_input_nodes):
            aliases.add(node)
        parent = node.args[0]
        from_source = isinstance(parent, torch.fx.Node) and parent in prefix
        if node.target == aten.expand.default and layout == layouts[parent]:
            if from_source and len(parent.users) != 1:
                return None
            symbols[node] = symbols[parent]
            if from_source:
                prefix.add(node)
            continue
        if from_source and not dense:
            if (copies or node.target != aten.clone.default or len(parent.users) != 1
                    or node.kwargs.get('memory_format') not in (None, torch.contiguous_format)
                    or not node.meta['val'].is_contiguous() or layout[0] != layouts[parent][0]):
                return None
            copies += 1
            symbols[node] = symbols[root]
            continue
        # The two view spellings both alias their input in the traced layouts.
        target = aten.view.default if node.target == aten._unsafe_view.default else node.target
        symbols[node] = (target, torch.fx.map_arg(node.args, bind), torch.fx.map_arg(node.kwargs, bind))
    return None


@lru_cache(maxsize=256)
def _demands_dense(body, args, index):
    from torch._subclasses.fake_tensor import FakeTensorMode, unset_fake_temporarily
    from torch.fx.experimental.proxy_tensor import disable_proxy_modes_tracing
    try:
        with unset_fake_temporarily(), disable_proxy_modes_tracing(), FakeTensorMode():
            before = _trace(body, args, index, False)
            if before is None or before[1] != 1:
                return False
            after = _trace(body, args, index, True)
            return after is not None and after[1] == 0 and before[0] == after[0]
    except (RuntimeError, TypeError, ValueError):
        return False


def _consumer_demands(user, source):
    schema = getattr(user.target, '_schema', None)
    if (user.op != 'call_function' or not schema or schema.is_mutable or any(r.alias_info for r in schema.returns)
            or user.kwargs or sum(a is source for a in user.args) != 1):
        return False
    body = _bodies.get(user.target)
    if body is None:
        if (schema.name.split('::')[0] != 'aten' or user.target.has_kernel_for_dispatch_key('CUDA')
                or not user.target.has_kernel_for_dispatch_key('CompositeImplicitAutograd')):
            return False
        body = user.target

    tensors = []
    args = []
    for arg in user.args:
        if isinstance(arg, torch.fx.Node):
            value = _value(arg)
            desc = _desc(value)
            if desc is None or any(torch._C._is_alias_of(value, t) for t in tensors):
                return False
            tensors.append(value)
            args.append(desc)
        elif type(arg) in (str, int, bool, float, type(None)):
            args.append(arg)
        else:
            return False
    return _demands_dense(body, tuple(args), next(i for i, arg in enumerate(user.args) if arg is source))


def _permutation(node, rank):
    if node.kwargs or len(node.args) < 2:
        return None
    if node.target == aten.permute.default:
        axes = node.args[1]
        if isinstance(axes, (tuple, list)) and len(axes) == rank and all(type(a) is int and -rank <= a < rank for a in axes):
            return tuple(a % rank for a in axes)
    if node.target == aten.transpose.int and rank and len(node.args) == 3:
        first, second = node.args[1:]
        if all(type(a) is int and -rank <= a < rank for a in (first, second)):
            axes = list(range(rank))
            axes[first], axes[second] = axes[second], axes[first]
            return tuple(axes)
    return None


def _layout_demand(root):
    from torch._prims_common import make_contiguous_strides_for
    val = _value(root)
    pending = [(root, tuple(range(val.ndim)))]
    views, snapshots = [], []
    wanted = None
    while pending:
        node, axes = pending.pop()
        value = _value(node)
        for user in node.users:
            perm = _permutation(user, len(axes))
            if perm is not None and user.args[0] is node:
                if not user.users or _desc(_value(user)) != _desc(value.permute(perm)):
                    return None
                views.append((user, node, perm))
                pending.append((user, tuple(axes[i] for i in perm)))
                index = 0
            else:
                if value.is_contiguous() or not _consumer_demands(user, node):
                    return None
                dense = make_contiguous_strides_for(value.shape)
                order = tuple(dense[axes.index(i)] for i in range(len(axes)))
                if wanted is not None and wanted != order:
                    return None
                wanted = order
                index = next(i for i, arg in enumerate(user.args) if arg is node)
            # Extern lowering can consult snapshots captured before AOT rewrites.
            if 'eager_input_vals' in user.meta:
                saved, keywords = user.meta['eager_input_vals']
                if keywords or index >= len(saved) or _desc(saved[index]) != _desc(value):
                    return None
                snapshots.append((user, index, node))
    return (wanted, views, snapshots) if wanted is not None else None


def propagate_dense_writes(gm):
    from torch.fx.passes.shape_prop import _extract_tensor_metadata
    changed = 0
    for node in gm.graph.nodes:
        contract = _writers.get(node.target)
        if contract is None or not node.users:
            continue
        val = _value(node)
        if _desc(val) is None:
            continue
        demand = _layout_demand(node)
        if demand is None:
            continue
        stride, views, snapshots = demand
        name, index, unit_axes = contract
        if stride == val.stride() or any(stride[i] != 1 for i in unit_axes):
            continue
        new = {node: val.new_empty_strided(val.shape, stride, requires_grad=val.requires_grad)}
        for view, parent, perm in views:
            new[view] = new[parent].permute(perm)
        for user, slot, source in snapshots:
            saved, keywords = user.meta['eager_input_vals']
            args = list(saved)
            args[slot] = new[source]
            user.meta['eager_input_vals'] = (tuple(args), keywords)
        if name in node.kwargs:
            node.kwargs = {**node.kwargs, name: list(stride)}
        else:
            args = list(node.args)
            args[index] = list(stride)
            node.args = tuple(args)
        for source, value in new.items():
            for key in ('val', 'example_value'):
                if key in source.meta:
                    source.meta[key] = value
            if 'tensor_meta' in source.meta:
                source.meta['tensor_meta'] = _extract_tensor_metadata(value)
        changed += 1
    return changed
