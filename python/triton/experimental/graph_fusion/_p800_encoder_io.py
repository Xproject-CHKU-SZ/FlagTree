"""Inference boundaries for host inputs, shared attention padding and column affine output."""
import operator
from pathlib import Path

import torch
from torch._inductor.custom_graph_pass import CustomGraphPass, get_hash_for_files
from torch._inductor.pattern_matcher import is_mutation_op

aten = torch.ops.aten


def compile_prepared_inference(model, prepare, backend, *, dynamic=False):
    """Run the adapter's declared preparation, including device copies, on every call."""
    from ._p800_candidate_capture import compile_forward
    compiled = compile_forward(model, backend=backend, fullgraph=False, dynamic=dynamic)

    def forward(batch):
        args, kwargs = prepare(batch)
        with torch.no_grad():
            return compiled(*args, **kwargs)
    return forward


@torch.library.custom_op("flagtree_p800::attention_pad", mutates_args=())
def _attention_pad(mask: torch.Tensor, pad: int) -> torch.Tensor:
    return aten.constant_pad_nd.default(mask, [0, pad], 0.0)


@_attention_pad.register_fake
def _fake_attention_pad(mask, pad):
    return aten.constant_pad_nd.default(mask, [0, pad], 0.0)


@torch.library.custom_op("flagtree_p800::packed_attention_bias", mutates_args=())
def _packed_attention_bias(mask: torch.Tensor, shape: list[int]) -> torch.Tensor:
    return _pack_bias(mask, shape)


def _pack_bias(mask, shape):
    batch, heads, queries, keys = shape
    # The P800 efficient-attention ABI accepts an FP32 additive bias. Widen the
    # already rounded values, including non-finite values and signed zero.
    dense = mask.expand(batch, 1, queries, keys).to(
        dtype=torch.float32, copy=True, memory_format=torch.contiguous_format)
    return dense.expand(batch, heads, queries, keys)


@_packed_attention_bias.register_fake
def _fake_packed_bias(mask, shape):
    return _pack_bias(mask, shape)


def _packed_sdpa_constraint(node, *args, **kwargs):
    from torch._inductor.lowering import sdpa_constraint
    # P800 consumes this private FP32 row directly. CUDA's 8-element bias
    # pitch would rematerialize the same bias at every attention reader.
    if (len(args) > 3 and isinstance(node.args[3], torch.fx.Node)
            and node.args[3].target == torch.ops.flagtree_p800.packed_attention_bias.default):
        constrained, kwargs = sdpa_constraint(node, *args[:3], None, *args[4:], **kwargs)
        return (*constrained[:3], args[3], *constrained[4:]), kwargs
    return sdpa_constraint(node, *args, **kwargs)


def repeated_padding(graph):
    """Group private materializations of the same padding within a mutation epoch."""
    groups = {}
    for node in graph.nodes:
        if is_mutation_op(node):
            yield from (group for group in groups.values() if len(group) > 1)
            groups.clear()
        if node.op != 'call_function' or node.target != aten.constant_pad_nd.default or node.kwargs:
            continue
        mask, padding, *fill = node.args
        value = node.meta.get('val')
        if (isinstance(mask, torch.fx.Node) and isinstance(padding, (tuple, list))
                and len(padding) == 2 and padding[0] == 0 and type(padding[1]) is int and padding[1] > 0
                and (not fill or fill == [0.0]) and value is not None and value.device.type == 'cuda'
                and value.ndim == 4 and _only_attention_bias_users(node)):
            groups.setdefault((mask, padding[1]), []).append(node)
    yield from (group for group in groups.values() if len(group) > 1)


def packed_reader(pad):
    """Only discard padding when a full logical slice removes precisely that padding."""
    source = pad.args[0].meta.get('val')
    if (source is None or source.dtype != torch.float16 or source.ndim != 4 or
            any(type(n) is not int or n < 1 for n in source.shape) or source.shape[1] != 1):
        return None
    if len(pad.users) != 1:
        return None
    sliced, = pad.users
    if (sliced.target != aten.slice.Tensor or sliced.kwargs or len(sliced.args) not in (4, 5) or
            sliced.args[1] not in (-1, 3) or sliced.args[2:4] != (0, source.shape[-1]) or
            sliced.args[4:] not in ((), (1,)) or len(sliced.users) != 1):
        return None
    expanded, = sliced.users
    if expanded.target != aten.expand.default or len(expanded.args) != 2 or expanded.kwargs:
        return None
    if not isinstance(expanded.args[1], (tuple, list)):
        return None
    shape = tuple(expanded.args[1])
    if (len(shape) != 4 or any(type(n) is not int or n <= 0 for n in shape) or
            shape[-1] != source.shape[-1] or any(m not in (1, n) for m, n in zip(source.shape, shape))):
        return None
    for user in expanded.users:
        if (user.target != aten._scaled_dot_product_efficient_attention.default or
                user.args[3] is not expanded or not isinstance(user.args[0], torch.fx.Node) or
                user.args[0].meta.get('val') is None or
                user.args[0].meta['val'].dtype != torch.float16):
            return None
    return shape, sliced, expanded


def share_attention_inputs(graph, *, pack):
    count = 0
    for group in list(repeated_padding(graph)):
        first = group[0]
        readers = [packed_reader(node) for node in group] if pack else []
        if readers and all(r is not None and r[0] == readers[0][0] for r in readers):
            from torch._inductor import lowering
            op = aten._scaled_dot_product_efficient_attention.default
            if lowering.maybe_layout_constraints(op) is lowering.sdpa_constraint:
                lowering.add_layout_constraint(op, _packed_sdpa_constraint)
            shape = readers[0][0]
            with graph.inserting_before(first):
                packed = graph.call_function(torch.ops.flagtree_p800.packed_attention_bias.default,
                                             (first.args[0], list(shape)))
                packed.meta['val'] = _pack_bias(first.args[0].meta['val'], shape)
            for node, (_, sliced, expanded) in zip(group, readers):
                expanded.replace_all_uses_with(packed)
                for dead in (expanded, sliced, node):
                    graph.erase_node(dead)
        else:
            # Keep the first result opaque to Inductor's pointwise inliner.
            first.target = torch.ops.flagtree_p800.attention_pad.default
            first.args = (first.args[0], first.args[1][1])
            for node in group[1:]:
                node.replace_all_uses_with(first)
                graph.erase_node(node)
        count += len(group) - 1
    return count


def _only_attention_bias_users(node):
    """Only share fresh storage when no alias escapes the attention readers."""
    todo = [node]
    visited = set()
    while todo:
        value = todo.pop()
        if value in visited:
            continue
        visited.add(value)
        if not value.users:
            return False
        for user in value.users:
            if user.op != 'call_function':
                return False
            if user.target in (aten.slice.Tensor, aten.expand.default) and user.args[0] is value:
                todo.append(user)
            elif not (user.target == aten._scaled_dot_product_efficient_attention.default
                      and len(user.args) >= 4 and user.args[3] is value and value not in user.args[:3]):
                return False
    return True


class SharedAttentionPadding(CustomGraphPass):
    def __init__(self, previous=None):
        self.previous = previous

    def uuid(self):
        # This pass and both tuned inner-compile rewrites are installed together.
        # Invalidate warm AOT entries even before a new inner graph is materialized.
        own_key = get_hash_for_files((__file__, *(str(Path(__file__).with_name(name)) for name in (
            '_p800_broadcast_trig.py', '_p800_strided_max.py', '_p800_strided_max_kernel.py', '_p800_strided_max.xpu'))))
        if self.previous is None:
            return own_key
        previous_key = self.previous.uuid() if isinstance(self.previous, CustomGraphPass) else None
        return (previous_key, own_key) if previous_key is not None else None

    def __call__(self, graph):
        if self.previous is not None:
            self.previous(graph)
        share_attention_inputs(graph, pack=False)


@torch.library.custom_op("flagtree_p800::column_affine", mutates_args=())
def _column_affine(x: torch.Tensor, bias: torch.Tensor, scale: torch.Tensor) -> torch.Tensor:
    out = torch.add(x, bias)
    return out.mul_(scale)


@_column_affine.register_fake
def _fake_column_affine(x, bias, scale):
    return torch.add(x, bias)


def route_column_affines(gm):
    """Use vendor broadcast add/mul for dense FP32 linear outputs with per-column scaling."""
    from ._model_inductor import _value
    records = []
    for node in list(gm.graph.nodes):
        if (node.op != 'call_function' or node.target not in (operator.mul, torch.mul, aten.mul.Tensor)
                or len(node.args) != 2 or node.kwargs):
            continue
        for linear, scale in (node.args, node.args[::-1]):
            if (not isinstance(linear, torch.fx.Node) or linear.op != 'call_function'
                    or linear.target != aten.linear.default or linear.kwargs or len(linear.args) != 3
                    or len(linear.users) != 1):
                continue
            activation, weight, bias = linear.args
            values = [_value(n) for n in (activation, weight, bias, scale, linear)]
            if any(not isinstance(v, torch.Tensor) or v.dtype != torch.float32 or v.device.type != 'cuda'
                   or v.layout != torch.strided for v in values):
                continue
            _, _, b, s, out = values
            if (out.ndim < 2 or not all(type(i) is int for v in (b, s, out) for i in v.shape)
                    or b.ndim != 1 or s.shape != b.shape or b.numel() != out.shape[-1]
                    or not all(v.is_contiguous() for v in (s, b, out))):
                continue
            linear.args = (activation, weight, None)
            node.target = torch.ops.flagtree_p800.column_affine.default
            node.args = (linear, bias, scale)
            records.append(dict(kind='native_column_affine', node=node.name, width=b.numel()))
            break
    if records:
        gm.graph.lint()
        gm.recompile()
    return records
