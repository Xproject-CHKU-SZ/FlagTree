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


def _trace(body, args, index, dense, repeats):
    tensors = [torch.empty_strided(a[0], a[1], dtype=a[2], device=a[3], requires_grad=a[4])
               if isinstance(a, tuple) else a for a in args]
    for dst, src in repeats:
        tensors[dst] = tensors[src]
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
            # A transparent consumer can materialize the same source more
            # than once. All branches must start with a dense copy, including
            # users that also read this tensor in a non-leading argument.
            if (node.target != aten.clone.default
                    or any(u.target != aten.clone.default for u in parent.users)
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
def _demands_dense(body, args, index, repeats):
    from torch._subclasses.fake_tensor import FakeTensorMode, unset_fake_temporarily
    from torch.fx.experimental.proxy_tensor import disable_proxy_modes_tracing
    try:
        with unset_fake_temporarily(), disable_proxy_modes_tracing(), FakeTensorMode():
            before = _trace(body, args, index, False, repeats)
            if before is None or before[1] == 0:
                return False
            after = _trace(body, args, index, True, repeats)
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

    tensors = {}
    repeats = []
    args = []
    for arg in user.args:
        if isinstance(arg, torch.fx.Node):
            # Preserve identical side operands in both traces and the cache
            # key. Distinct nodes sharing storage still need an alias proof.
            if arg in tensors:
                pos, _ = tensors[arg]
                repeats.append((len(args), pos))
                args.append(args[pos])
                continue
            value = _value(arg)
            desc = _desc(value)
            if desc is None or any(torch._C._is_alias_of(value, t) for _, t in tensors.values()):
                return False
            tensors[arg] = (len(args), value)
            args.append(desc)
        elif type(arg) in (str, int, bool, float, type(None)):
            args.append(arg)
        else:
            return False
    return _demands_dense(body, tuple(args), tensors[source][0], tuple(repeats))


def _view_axes(node, rank, *, transpose):
    # The source stays positional so all downstream user and snapshot checks
    # still refer to argument zero. Bind only the dimension arguments.
    if not node.args:
        return None
    args = node.args[1:]
    if transpose:
        names = ('dim0', 'dim1')
        if len(args) > 2 or set(node.kwargs) != set(names[len(args):]):
            return None
        dims = (*args, *(node.kwargs[k] for k in names[len(args):]))
        if not all(type(a) is int and -rank <= a < rank for a in dims):
            return None
        first, second = dims
        axes = list(range(rank))
        axes[first], axes[second] = axes[second], axes[first]
        return tuple(axes)
    if node.kwargs:
        if args or set(node.kwargs) != {'dims'}:
            return None
        args = (node.kwargs['dims'],)
    axes = args[0] if len(args) == 1 and isinstance(args[0], (tuple, list)) else args
    if len(axes) == rank and all(type(a) is int and -rank <= a < rank for a in axes):
        order = tuple(a % rank for a in axes)
        if len(set(order)) == rank:
            return order
    return None


def _permutation(node, rank):
    if node.target in (aten.permute.default, aten.transpose.int):
        return _view_axes(node, rank, transpose=node.target == aten.transpose.int)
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


def _private_dense_copy(node, value):
    # A writable_strides producer is fresh. Its only use can be an explicit
    # contiguous copy from reshape/contiguous; no native decomposition needed.
    if value.is_contiguous() or value.requires_grad or len(node.users) != 1:
        return None
    copy = next(iter(node.users))
    if (copy.op != 'call_function' or copy.target != aten.clone.default or copy.args != (node,)
            or copy.kwargs != {'memory_format': torch.contiguous_format} or not copy.users):
        return None
    from torch._prims_common import make_contiguous_strides_for
    dense = make_contiguous_strides_for(value.shape)
    if _desc(_value(copy)) == (tuple(value.shape), tuple(dense), value.dtype, value.device, False):
        return copy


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
        copy = _private_dense_copy(node, val)
        demand = (_value(copy).stride(), [], []) if copy is not None else _layout_demand(node)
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
        if copy is not None:
            copy.replace_all_uses_with(node)
            gm.graph.erase_node(copy)
        changed += 1
    return changed
