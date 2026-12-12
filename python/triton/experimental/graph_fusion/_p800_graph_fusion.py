"""Form fusion regions along dataflow edges and price alternative materialization boundaries."""
from collections import Counter
from functools import wraps
import json

import torch
from torch._inductor.lowering import register_lowering
from torch._inductor.virtualized import ops

from . import _p800_row_fusion as row
from ._model_inductor import _value

# These opcodes have a single-result FP32 pointwise lowering. New emitters can
# consume the same regions without changing discovery or the boundary objective.
_UNARY = {getattr(torch.ops.aten, name).default: name
          for name in ('erf', 'exp', 'log1p', 'sigmoid', 'tanh')}
_EAGER = dict(row._EVAL, **{name: target for target, name in _UNARY.items()})


def opcode(node):
    return _UNARY.get(node.target) or row._PRIMITIVES.get(node.target, node.target)


def point(node):
    return row._point(node) or (node.op == 'call_function' and node.target in _UNARY
                                and len(node.args) == 1 and not node.kwargs)


def point_operand(node, device):
    value = _value(node)
    return (isinstance(value, torch.Tensor) and value.device == device and value.dtype == torch.float32
            and value.layout == torch.strided and not value.is_neg() and not value.is_conj()
            and all(type(n) is int and n > 0 for n in value.shape))


def logical_io(block):
    """Charge each distinct input read and escaping output write once per launch."""
    inputs = {n for op in block for n in op.all_input_nodes if n not in block}
    outputs = {n for n in block if any(user not in block for user in n.users)}
    def size(node):
        t = _value(node)
        return t.numel() * t.element_size() if isinstance(t, torch.Tensor) else 0
    return sum(map(size, inputs)) + sum(map(size, outputs))


def savings(before, after):
    return (len(before) - len(after),
            sum(map(logical_io, before)) - sum(map(logical_io, after)))


def profitable(gain):
    launches, size = gain
    return launches >= 0 and size >= 0 and (launches > 0 or size > 0)


@torch.library.custom_op('flagtree_p800::pointwise_region', mutates_args=())
def _region(inputs: list[torch.Tensor], expression: str) -> torch.Tensor:
    return evaluate(json.loads(expression), inputs, _EAGER.__getitem__, float)


@_region.register_fake
def _fake(inputs, expression):
    return inputs[0].new_empty(torch.broadcast_shapes(*(t.shape for t in inputs)))


def evaluate(steps, inputs, resolve, constant):
    values = []
    for op, *args in steps:
        if op == 'input':
            result = inputs[args[0]]
        elif op == 'constant':
            result = constant(args[0])
        else:
            result = resolve(op)(*(values[i] for i in args))
        values.append(result)
    return values[-1]


@register_lowering(torch.ops.flagtree_p800.pointwise_region.default, type_promotion_kind=None)
def _lower(inputs, expression):
    from torch._inductor.lowering import broadcast_tensors, make_pointwise
    steps = json.loads(expression)
    def inner(*values):
        return evaluate(steps, values, lambda op: getattr(ops, op),
                        lambda v: ops.constant(v, torch.float32))
    return make_pointwise(inner)(*broadcast_tensors(*inputs))


@torch.library.custom_op('flagtree_p800::shared_pointwise_region', mutates_args=())
def _shared_region(inputs: list[torch.Tensor], expression: str) -> torch.Tensor:
    return evaluate(json.loads(expression), inputs, _EAGER.__getitem__, float)


_shared_region.register_fake(_fake)


@register_lowering(torch.ops.flagtree_p800.shared_pointwise_region.default, type_promotion_kind=None)
def _lower_shared(inputs, expression):
    from torch._inductor.virtualized import V
    result = _lower(inputs, expression)
    result.realize()
    V.graph.no_fuse_buffer_names.add(result.get_name())
    return result


def fuse_graph(gm):
    """Visit the entire FX DAG in producer order, then emit non-overlapping regions."""
    nodes = list(gm.graph.nodes)
    position = {n: i for i, n in enumerate(nodes)}
    blocks = {}
    audits = []
    cuts = Counter()
    chosen_rows = {}

    def movable(block, dest):
        # Conservative over opaque calls and writes; never move a read past either.
        return all(n in block or row._may_cross(n)
                   for n in nodes[min(position[x] for x in block)+1:position[dest]])

    for node in nodes:
        val = row._metadata(node)
        if val is None:
            continue
        if point(node):
            block = {node}
            for parent in node.all_input_nodes:
                if parent not in blocks or len(parent.users) != 1:
                    continue
                upstream = blocks[parent]
                trial = block | upstream
                if len(trial) > 32 or not movable(trial, node):
                    continue
                # A single iteration domain and no implicit promotion or transfer.
                leaves = {n for op in trial for n in op.all_input_nodes if n not in trial}
                if len(leaves) > 8 or any(not point_operand(n, val.device) for n in leaves):
                    continue
                if not profitable(savings((block, upstream), (trial,))):
                    continue
                block = trial
                del blocks[parent]
            if all(point_operand(n, val.device) for n in node.all_input_nodes):
                blocks[node] = block
            continue

        # Only code generation depends on the destination capability. Candidate
        # pointwise blocks above have already been found, even in reduction-free graphs.
        for kind in ('softmax', 'layernorm'):
            target = row._anchor(node, kind)
            if target is not None:
                break
        else:
            continue
        root, weight, bias, eps = target
        if root not in blocks:
            continue
        group = blocks[root]
        if any(position[u] < position[node] for u in root.users if u is not node):
            cuts['earlier_reader'] += 1
            continue
        # Compute each executable suffix forward within the producer region. The
        # remainder still costs a launch and every value exported from it costs a write.
        suffixes = {}
        for op in sorted(group, key=position.get):
            if not row._point(op):
                continue
            subset = {op}
            for parent in op.all_input_nodes:
                trial = subset | suffixes.get(parent, set())
                if len(trial) <= 8 and row._leaf_plan(op, trial, _value(op).shape, val.device, kind):
                    subset = trial
            suffixes[op] = subset
        suffix = suffixes.get(root)
        if not suffix:
            continue
        best = None
        proposals = []
        for members in (suffix, {root}):
            if any(any(u not in members for u in n.users) for n in members if n is not root):
                continue
            if not movable(members, node):
                continue
            plan = row._leaf_plan(root, members, val.shape, val.device, kind)
            if not plan:
                continue
            remainder = group - members
            after = ([remainder] if remainder else []) + [members | {node}]
            gain = savings([group, {node}], after)
            if (len(members), *gain) not in proposals:
                proposals.append((len(members), *gain))
            if profitable(gain) and (best is None or gain > best[0]):
                best = gain, members, plan
        if best is None:
            cuts['row_no_saving' if proposals else 'row_illegal'] += 1
            if proposals:
                audits.append(dict(kind='cut', consumer=node.name, producer=root.name,
                                   operations=[opcode(n) for n in sorted(group,key=position.get)],
                                   alternatives=proposals))
            continue
        gain, members, plan = best
        del blocks[root]
        # A partial cut can leave more than one live output. Let native Inductor
        # schedule that remainder; do not wrap it as a single-output region.
        chosen_rows[node] = kind, target, members, plan, gain, proposals

    # Emit in *reverse* order. All stored leaves are still valid FX nodes; later
    # replacement of each producer updates existing consumers, including new ones.
    for dest in reversed(nodes):
        if dest in chosen_rows:
            kind, target, members, plan, gain, proposals = chosen_rows[dest]
            result = row.emit(gm.graph, dest, kind, target, members, plan, position)
            result.update(saved_launches=gain[0], saved_bytes=gain[1], alternatives=proposals)
            audits.append(result)
        elif dest in blocks and len(blocks[dest]) > 1:
            block = blocks[dest]
            steps, leaves = row._program(dest, block, opcode)
            before = [{n} for n in block]
            launches, size = savings(before, [block])
            with gm.graph.inserting_before(dest):
                fused = gm.graph.call_function(torch.ops.flagtree_p800.pointwise_region.default,
                                               (leaves, json.dumps(steps, separators=(',', ':'))))
                fused.meta = dict(dest.meta)
            dest.replace_all_uses_with(fused)
            audits.append(dict(kind='pointwise', node=fused.name, steps=steps,
                               members=[n.name for n in sorted(block, key=position.get)],
                               saved_launches=launches, saved_bytes=size))
            for n in sorted(block, key=position.get, reverse=True):
                gm.graph.erase_node(n)
    if audits:
        gm.graph.lint()
        gm.recompile()
    return [dict(kind='graph_scan', visited=len(nodes), cuts=dict(cuts)), *audits]


def apply(gm):
    if row.mode() not in ('graph', 'global'):
        return []
    device = next((t.device for n in gm.graph.nodes if (t := row._metadata(n)) is not None), None)
    if device is None or not row._on_p800(device) or not row.toolchain_available():
        return []
    if row.mode() == 'global':
        from ._p800_global_fusion import fuse_graph as global_fusion
        return global_fusion(gm)
    return fuse_graph(gm)


def with_graph_fusion(compiler, audit=None, *, schedule=None):
    # Capture the policy in this compiler. Other guarded graphs in the same
    # process may be compiling or running a different policy.
    schedule = row.mode() if schedule is None else schedule
    if schedule not in ('graph', 'global'):
        return compiler
    @wraps(compiler)
    def run(gm, *args, **kwargs):
        if not kwargs.get('is_backward') and kwargs.get('is_inference', True):
            if schedule == 'global':
                device = next((v.device for n in gm.graph.nodes if (v := row._metadata(n)) is not None),None)
                if device is not None and row._on_p800(device) and row.toolchain_available():
                    from ._engine_runtime import compile_plans
                    return compile_plans(gm,args,kwargs,compiler,audit)
                return compiler(gm, *args, **kwargs)
            records = apply(gm)
            if audit is not None:
                audit.setdefault('graph_fusion', []).extend(records)
        return compiler(gm, *args, **kwargs)
    return run
