"""Storage contracts derived from the selected functional tile graph."""
import json
import operator
import os

import torch
from torch._inductor import ir
from torch._inductor.virtualized import V

from ._model_inductor import _value


def storage_policy():
    policy = os.getenv("FLAGTREE_P800_STORAGE_CONTRACT", "both")
    if policy not in ("off", "layout", "overwrite", "both"):
        raise ValueError(f"Unknown P800 storage policy {policy}")
    return policy


def _functional(node):
    schema = getattr(node.target, "_schema", None)
    return (node.op == "call_function" and schema is not None and not schema.is_mutable
            and not any(result.alias_info for result in schema.returns))


def private_slot(call):
    """Prove exclusive ownership in the final graph, including its public outputs.

    Other readers are allowed only when they produce a fresh value consumed
    by this row. This gives a read-before-write dependency independent of
    scheduling order. Views, escaping uses and duplicate operands block reuse.
    """
    inputs, weight, bias, spec, _ = call.args
    kind, _, shapes, dual, _, _ = json.loads(spec)
    if kind != 'softmax' or dual or weight is not None or bias is not None:
        return None
    output = tuple(torch.broadcast_shapes(*shapes))
    for idx, source in enumerate(inputs):
        val = _value(source)
        if (not _functional(source) or len(source.target._schema.returns) != 1
                or not isinstance(val, torch.Tensor) or tuple(val.shape) != output
                or val.dtype != torch.float32 or not val.is_contiguous() or val.storage_offset() != 0
                or call not in source.users or inputs.count(source) != 1):
            continue
        if any(u not in inputs or not _functional(u) or len(u.target._schema.returns) != 1
               for u in source.users if u is not call):
            continue
        return idx
    return None


def owned_ir_buffer(inputs, idx):
    """Recheck physical allocation after Inductor realizes views and externs."""
    allocated = []
    for tensor in inputs:
        node = tensor
        while isinstance(node, (ir.TensorBox, ir.StorageBox)):
            node = node.data
        allocated.append(node)
    target = allocated[idx]
    producer = V.graph.current_node.args[0][idx]
    if isinstance(target, ir.MultiOutput) and len(target.inputs) == 1:
        op = target.inputs[0]
    else:
        op = target
    # A lazy expression or an elided clone can resolve to someone else's storage.
    # At this ABI only a checked, newly allocated extern result is writable.
    if not isinstance(op, ir.FallbackKernel) or op.op_overload != producer.target:
        return False
    return all(src.get_name() != target.get_name() for i, src in enumerate(allocated) if i != idx)


def _output_contract(clone):
    aten = torch.ops.aten
    if clone.target != aten.clone.default or clone.kwargs.get('memory_format') != torch.contiguous_format:
        return None
    from ._patterns import _bind
    args = _bind(clone, ('self', 'memory_format'))
    transpose = args['self'] if args else None
    if (not isinstance(transpose, torch.fx.Node) or transpose.target != aten.permute.default
            or set(transpose.users) != {clone}):
        return None
    permute = _bind(transpose, ('self', 'dims'))
    if not permute:
        return None
    op, axes = permute['self'], permute['dims']
    if (not isinstance(op, torch.fx.Node) or not isinstance(axes, (tuple, list))
            or not all(type(axis) is int for axis in axes)):
        return None
    if (op.target != torch.ops.flagtree_p800.precision_matmul.default or set(op.users) != {transpose}
            or op.args[2:] != ('matmul',) or sorted(axes) != list(range(4)) or axes[-1] != 3
            or tuple(axes) == (0, 1, 2, 3)):
        return None
    x, y = (_value(v) for v in op.args[:2])
    from ._p800_strided_product import can_emit
    if not can_emit(x,y,axes):
        return None
    expected = (*x.shape[:-1],y.size(-1))
    if tuple(_value(clone).shape) != tuple(expected[a] for a in axes) or not _value(clone).is_contiguous():
        return None
    return op, tuple(axes)


def apply_contracts(gm):
    policy = storage_policy()
    if policy == 'off':
        return []
    graph = gm.graph
    records = []
    for node in list(graph.nodes):
        if node.op != 'call_function':
            continue
        if policy in ('both','overwrite') and node.target == torch.ops.flagtree_p800.tile_row.default:
            slot = private_slot(node)
            if slot is not None:
                node.args = (*node.args[:-1], node.args[-1] + ':private-row:' + str(slot))
                records.append(dict(kind='row_storage', source=node.args[0][slot].name, slot=slot,
                                    bytes=_value(node.args[0][slot]).numel()*4))
        if policy in ('both','layout'):
            contract = _output_contract(node)
            if contract:
                from ._p800_strided_product import product
                op, axes = contract
                with graph.inserting_before(node):
                    out = graph.call_function(product,(op.args[0],op.args[1],list(axes)))
                out.meta = dict(node.meta)
                node.replace_all_uses_with(out)
                records.append(dict(kind='matrix_output_layout', order=list(axes),
                                    logical_bytes=2*_value(node).numel()*4))
    if records:
        graph.eliminate_dead_code()
    # Inspect the final use-def graph after scheduling. Mutation or opaque
    # Python code can make an otherwise private intermediate observable.
    functional = all(
        n.op in ('placeholder', 'get_attr', 'output') or
        (n.op == 'call_function' and (n.target is operator.getitem or
         (getattr(n.target, '_schema', None) is not None and not n.target._schema.is_mutable)))
        for n in graph.nodes
    )
    if functional and policy in ('both', 'layout'):
        from ._storage_layout import propagate_dense_writes
        count = propagate_dense_writes(gm)
        if count:
            records.append(dict(kind='consumer_layout', count=count))
    if functional and policy in ('both', 'overwrite'):
        from ._scalar_projection import fold_scalar_projections
        count = fold_scalar_projections(gm)
        if count:
            records.append(dict(kind='scalar_projection', count=count))
    if records:
        graph.eliminate_dead_code()
        graph.lint()
        gm.recompile()
    return records
