"""Propose product stores from a downstream dense layout before AOT flattens batch axes."""
import math
import operator
from statistics import median
from typing import NamedTuple

import torch
from torch import fx

from ._model_inductor import _value
from ._p800_strided_product import can_emit, product


from ._resource_benchmark import raise_if_device_fault


def _permute_order(node, rank):
    from ._storage_layout import _view_axes
    if not isinstance(node, fx.Node):
        return None
    aten = torch.ops.aten
    transpose = (node.op == 'call_method' and node.target == 'transpose' or
                 node.op == 'call_function' and node.target in (torch.transpose, aten.transpose.int))
    if not transpose and not (node.op == 'call_method' and node.target == 'permute' or
                              node.op == 'call_function' and node.target in (torch.permute, aten.permute.default)):
        return None
    axes = _view_axes(node, rank, transpose=transpose)
    return list(axes) if axes is not None else None


class Demand(NamedTuple):
    name: str
    order: tuple
    # Independent copies must retain distinct storage when observable.
    access: str


class Site(NamedTuple):
    demands: tuple
    orders: tuple
    restore_original: bool


def _dense_copy(node):
    aten = torch.ops.aten
    contiguous = (node.op == 'call_method' and node.target == 'contiguous' or
                  node.op == 'call_function' and (node.target == aten.contiguous.default or
                  str(node.target) == 'flagtree_p800.model_contiguous.default'))
    clone = (node.op == 'call_method' and node.target == 'clone' or
             node.op == 'call_function' and node.target in (torch.clone, aten.clone.default))
    return (len(node.args) == 1 and (contiguous and not node.kwargs or
            (contiguous or clone) and node.kwargs == {'memory_format': torch.contiguous_format}))


def _reads_values(node):
    # These operations produce fresh results and do not observe storage identity.
    if 'out' in node.kwargs:
        return False
    if node.op == 'call_method':
        return node.target in ('add', 'sub', 'mul', 'neg', 'relu', 'sin', 'cos', 'matmul')
    schema = getattr(node.target, '_schema', None)
    if (node.op == 'call_function' and schema is not None and schema.name.startswith('aten::')
            and torch.Tag.pointwise in getattr(node.target, 'tags', ()) and not schema.is_mutable
            and all(r.alias_info is None and isinstance(r.type, torch.TensorType) for r in schema.returns)):
        return True
    aten = torch.ops.aten
    return node.op == 'call_function' and node.target in (
        operator.add, operator.sub, operator.mul, operator.neg, operator.matmul, torch.add, torch.sub,
        torch.mul, torch.neg, torch.relu, torch.sin, torch.cos, torch.matmul,
        aten.add.Tensor, aten.sub.Tensor, aten.mul.Tensor, aten.neg.default, aten.relu.default,
        aten.sin.default, aten.cos.default, aten.matmul.default, aten.mm.default, aten.linear.default)


def _access(users):
    # A read-only view can expose the storage at any later use, including a graph return.
    views = ('view', 'reshape', 'permute', 'transpose', 'flatten', 'narrow', 'select', 'squeeze', 'unsqueeze', 'detach')
    pending, seen, result = list(users), set(), 'read_only'
    while pending:
        user = pending.pop()
        if user in seen:
            continue
        seen.add(user)
        if user.op == 'output':
            result = 'returned'
        elif not _reads_values(user):
            schema = getattr(user.target, '_schema', None)
            if (user.op == 'call_method' and user.target in views or
                    user.op == 'call_function' and schema is not None and not schema.is_mutable and
                    schema.name.removeprefix('aten::') in views and schema.name.startswith('aten::')):
                pending.extend(user.users)
            else:
                return 'private_copy'
    return result


def _matmul_operands(node):
    # Bind once by argument role for discovery, calibration and rewriting.
    if node.op == 'call_method' and node.target == 'matmul':
        names = ('self', 'other')
    elif node.op == 'call_function' and node.target in (torch.matmul, torch.ops.aten.matmul.default):
        names = ('input' if node.target is torch.matmul else 'self', 'other')
    elif node.op == 'call_function' and node.target is operator.matmul:
        return node.args if len(node.args) == 2 and not node.kwargs else None
    else:
        return None
    if len(node.args) > 2 or set(node.kwargs) != set(names[len(node.args):]):
        return None
    return (*node.args, *(node.kwargs[n] for n in names[len(node.args):]))


def discover(graph):
    """Collect the layout demands of every branch before choosing a physical store."""
    sites = {}
    for mm in graph.nodes:
        operands = _matmul_operands(mm)
        if operands is None:
            continue
        x, y = map(_value, operands)
        if not can_emit(x, y, (0, 1, 2, 3)):
            continue
        demands, orders, external = [], [], []
        for perm in mm.users:
            axes = _permute_order(perm, 4)
            value = _value(perm)
            if axes is None or sorted(axes) != list(range(4)) or not isinstance(value, torch.Tensor) or value.is_contiguous():
                external.append(perm)
                continue
            for use in perm.users:
                result = _value(use)
                if not (_dense_copy(use) and isinstance(result, torch.Tensor) and result.is_contiguous()):
                    external.append(use)
                    continue
                order = tuple(axes)
                demands.append(Demand(use.name, order, _access(use.users)))
                if order not in orders and can_emit(x, y, order):
                    orders.append(order)
        if not orders or _access(external) == 'private_copy':
            continue
        if external:
            original = _value(mm)
            if not isinstance(original, torch.Tensor) or not original.is_contiguous():
                continue
        sites[mm.name] = Site(tuple(demands), tuple(orders), bool(external))
    return sites


def _emit(graph, x, y, demands, order, restore):
    """Materialize each layout once when readers can share it, and isolate observable copies."""
    from ._p800_model_schedule import _contiguous
    aten = torch.ops.aten
    identity = tuple(range(4))
    if order is None:
        original = graph.call_function(aten.matmul.default, (x, y))
        values = []
        for axes, _ in demands:
            perm = graph.call_function(aten.permute.default, (original, list(axes)))
            values.append(graph.call_function(_contiguous._opoverload, (perm,)))
        return values, original

    direct = graph.call_function(product, (x, y, list(order)))
    shared = {order: direct}
    returned = set()

    def materialize(axes):
        perm = [order.index(i) for i in axes]
        view = graph.call_function(aten.permute.default, (direct, perm))
        return graph.call_function(_contiguous._opoverload, (view,))

    original = materialize(identity) if restore else None
    values = []
    for axes, access in demands:
        isolated = access == 'private_copy' or access == 'returned' and axes in returned
        if len(demands) > 1 and isolated:
            value = materialize(axes)
        else:
            if axes not in shared:
                shared[axes] = materialize(axes)
            value = shared[axes]
        if access == 'returned':
            returned.add(axes)
        values.append(value)
    return values, original


def _compiled_region(x, y, demands, order, restore, compile_region):
    from ._model_inductor import refresh_graph_metadata
    graph = fx.Graph()
    a, b = graph.placeholder('a'), graph.placeholder('b')
    values, original = _emit(graph, a, b, demands, order, restore)
    graph.output(tuple(values + ([original] if restore else [])))
    gm = fx.GraphModule({}, graph)
    refresh_graph_metadata(gm, [x, y])
    return compile_region(gm, [x, y])


def _measure(x, y, demands, orders, restore, tolerance, compile_region):
    from ._resource_benchmark import paired_end_to_end
    original = _compiled_region(x, y, demands, None, restore, compile_region)
    expected = original(x, y)
    functions = {'original': original}
    errors = {}
    for key, order in orders.items():
        try:
            compiled = _compiled_region(x, y, demands, order, restore, compile_region)
            outputs = compiled(x, y)
            if len(outputs) != len(expected) or any(a.stride() != b.stride() for a, b in zip(outputs, expected)):
                raise ValueError('consumer output structure or stride differs')
            for a, b in zip(outputs, expected):
                torch.testing.assert_close(a.detach().cpu(), b.detach().cpu(), equal_nan=True, **tolerance)
            functions[key] = compiled
        except Exception as error:
            raise_if_device_fault(error)
            errors[key] = repr(error)
    samples = paired_end_to_end(functions, (x, y), count=20, warmup=4)
    times = {key: median(values) for key, values in samples.items()}
    if not all(math.isfinite(t) and t > 0 for t in times.values()):
        raise ValueError('invalid region timing')
    return dict(median_us=times, samples_us=samples, winner=min(times, key=times.get), rejected_orders=errors)


def choose(gm, sites, args, tolerance, audit, compile_region):
    """Compare the complete branch region once per actual operand and consumer signature."""
    decisions, eligible, winners, alternate_orders = {}, {}, {}, {}
    class Measure(fx.Interpreter):
        def run_node(self, node):
            if node.name in sites:
                x, y = fx.map_arg(_matmul_operands(node), self.env.__getitem__)
                site = sites[node.name]
                demands = tuple((d.order, d.access) for d in site.demands)
                orders = {('direct' if len(site.orders) == 1 else 'direct_' + ''.join(map(str, axes))): axes
                          for axes in site.orders if can_emit(x, y, axes)}
                key = (x.device, demands, tuple(orders.values()), site.restore_original,
                       *((tuple(v.shape), tuple(v.stride()), v.dtype, v.storage_offset()) for v in (x, y)))
                if key not in decisions:
                    row = dict(axes=site.orders[0], orders=orders, demands=demands, restore_original=site.restore_original,
                               inputs=[list(v.shape) for v in (x,y)], strides=[list(v.stride()) for v in (x,y)], sites=[])
                    audit.append(row)
                    try:
                        row.update(_measure(x, y, demands, orders, site.restore_original, tolerance, compile_region))
                    except Exception as error:
                        row.update(winner='original', median_us={}, error=repr(error))
                        raise_if_device_fault(error)
                    decisions[key] = row
                decision = decisions[key]
                decision['sites'].append(node.name)
                times = decision['median_us']
                valid = [name for name in orders if name in times]
                if valid:
                    best = min(valid, key=times.get)
                    eligible[node.name] = (site, orders[best])
                    if decision['winner'] == best:
                        winners[node.name] = eligible[node.name]
                    if len(valid) > 1:
                        for name in valid:
                            alternate_orders.setdefault(name, {})[node.name] = (site, orders[name])
            return super().run_node(node)
    Measure(gm).run(*args)
    return eligible, winners, alternate_orders


def apply(gm, plan):
    """Recheck all original uses after tuning, including escaping outputs and private copies."""
    legal = discover(gm.graph)
    nodes = {n.name: n for n in gm.graph.nodes}
    records = []
    for name, (site, order) in plan.items():
        if legal.get(name) != site or order not in site.orders:
            continue
        mm = nodes[name]
        copies = [nodes[d.name] for d in site.demands]
        perms = tuple(dict.fromkeys(n.args[0] for n in copies))
        with gm.graph.inserting_before(mm):
            values, restored = _emit(gm.graph, *_matmul_operands(mm), [(d.order, d.access) for d in site.demands],
                                     order, site.restore_original)
        for old, new in zip(copies, values):
            new.meta = dict(old.meta)
            old.replace_all_uses_with(new)
            gm.graph.erase_node(old)
        for perm in perms:
            if not perm.users:
                gm.graph.erase_node(perm)
        if restored is not None:
            restored.meta = dict(mm.meta)
            mm.replace_all_uses_with(restored)
        gm.graph.erase_node(mm)
        records.append(dict(kind='matrix_output_layout', producer=name, consumer=site.demands[0].name,
                            consumers=[d.name for d in site.demands], order=list(order), restore_original=site.restore_original))
    if records:
        gm.graph.lint()
        gm.recompile()
    return records


def check_output_storage(actual, reference):
    """Gate multi-consumer rewrites after lowering, when their public aliasing is observable."""
    from torch.utils._pytree import tree_leaves
    pairs = [(a, b) for a, b in zip(tree_leaves(actual), tree_leaves(reference))
             if isinstance(b, torch.Tensor) and b.layout == torch.strided]
    for i, (a, b) in enumerate(pairs):
        if a.stride() != b.stride() or a.storage_offset() != b.storage_offset():
            raise ValueError('public output stride or storage offset changed')
        for x, y in pairs[:i]:
            if torch._C._is_alias_of(a, x) != torch._C._is_alias_of(b, y):
                raise ValueError('public outputs no longer have the same storage relationships')
