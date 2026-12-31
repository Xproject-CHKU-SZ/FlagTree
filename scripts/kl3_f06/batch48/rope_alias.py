"""M195. Preserve XMLIR RoPE double writes without exporting aliases to AOT."""
import operator

import torch
from torch import fx

SCHEMA = ('custom_ops::fused_rope_forward(Tensor q, Tensor? k, Tensor? freqs, Tensor? cos, '
          'Tensor? sin, Tensor? cu_seqlens, str layout, bool interleaved, *, '
          'Tensor(a!) q_emb, Tensor(b!) k_emb) -> (Tensor(a!), Tensor(b!))')


@torch.library.custom_op('flagtree_p800::rope_write', mutates_args=('q_emb', 'k_emb'))
def _write(q: torch.Tensor, k: torch.Tensor | None, freqs: torch.Tensor | None,
           cos: torch.Tensor | None, sin: torch.Tensor | None, cu_seqlens: torch.Tensor | None,
           layout: str, interleaved: bool, q_emb: torch.Tensor, k_emb: torch.Tensor) -> None:
    torch.ops.custom_ops.fused_rope_forward.default(
        q, k, freqs, cos, sin, cu_seqlens, layout, interleaved, q_emb=q_emb, k_emb=k_emb)


@_write.register_fake
def _fake(q, k, freqs, cos, sin, cu_seqlens, layout, interleaved, q_emb, k_emb):
    return None


def _private(buf, source, call):
    if not isinstance(buf, fx.Node) or any(u < call for u in buf.users):
        return False
    if source is None:
        return (buf.op == 'call_function' and buf.target is torch.empty and buf.args == (0,)
                and 'out' not in buf.kwargs)
    if buf.op != 'call_method' or buf.target != 'fill_' or buf.args[1:] != (0,):
        return False
    base = buf.args[0]
    return (isinstance(base, fx.Node) and base.op == 'call_function'
            and base.target is torch.empty_like and base.args == (source,)
            and 'out' not in base.kwargs and set(base.users) == {buf})


def protect_rope(gm):
    """Match the measured forward only. Other mutation signatures remain visible to AOT."""
    packet = getattr(torch.ops.custom_ops, 'fused_rope_forward', None)
    target = getattr(packet, 'default', None)
    if target is None or str(target._schema) != SCHEMA:
        return 0
    count = 0
    keys = ('q', 'k', 'freqs', 'cos', 'sin', 'cu_seqlens', 'layout', 'interleaved')
    for node in list(gm.graph.nodes):
        if node.op != 'call_function' or node.target not in (packet, target):
            continue
        if len(node.args) > len(keys) or set(node.kwargs).intersection(keys[:len(node.args)]):
            continue
        bound = dict(zip(keys, node.args), **node.kwargs)
        if set(bound) != {*keys, 'q_emb', 'k_emb'}:
            continue
        inputs = tuple(bound[k] for k in keys)
        outputs = bound['q_emb'], bound['k_emb']
        if (outputs[0] is outputs[1] or inputs[0] is None
                or any(out is arg for out in outputs for arg in inputs)
                or not all(_private(buf, src, node) for buf, src in zip(outputs, inputs))):
            continue
        users = list(node.users)
        if any(u.op != 'call_function' or u.target is not operator.getitem or len(u.args) != 2
               or type(u.args[1]) is not int or u.args[1] not in (-2, -1, 0, 1) for u in users):
            continue
        for user in users:
            user.replace_all_uses_with(outputs[user.args[1]])
            gm.graph.erase_node(user)
        node.target = _write._opoverload
        node.args, node.kwargs = (*inputs, *outputs), {}
        node.meta.pop('val', None)
        node.meta.pop('example_value', None)
        count += 1
    if count:
        gm.graph.lint()
        gm.recompile()
    return count
