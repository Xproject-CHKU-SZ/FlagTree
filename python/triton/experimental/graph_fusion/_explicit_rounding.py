"""Preserve an observable low-precision conversion across AOT and Inductor (M67)."""
from functools import lru_cache

import torch
from torch import fx


def _cast(node):
    if node.op == 'call_function' and node.target is torch.ops.aten._to_copy.out:
        # Only a private, freshly allocated destination followed by widening.
        # A public out=, an alias or a second observer must keep its identity.
        out = node.kwargs.get('out')
        return (isinstance(out, fx.Node) and out.op == 'call_function'
                and out.target in (torch.empty_like, torch.zeros_like, torch.ops.aten.empty_like.default,
                                   torch.ops.aten.zeros_like.default)
                and 'out' not in out.kwargs and set(out.users) == {node}
                and all(u.op == 'call_method' and u.target == 'float' and u.args == (node,) and not u.kwargs
                        for u in node.users))
    if 'out' in node.kwargs or getattr(getattr(node.target, '_schema', None), 'is_mutable', False):
        return False
    if node.op == 'call_method':
        return node.target in ('to', 'type', 'type_as', 'half', 'bfloat16', 'new_tensor')
    if node.op != 'call_function':
        return False
    if node.target in (torch.as_tensor, torch.asarray, torch.tensor, torch.Tensor.to, torch.Tensor.type, torch.Tensor.type_as,
                       torch.Tensor.half, torch.Tensor.bfloat16, torch._cast_Half):
        return True
    name = getattr(getattr(node.target, '_schema', None), 'name', None)
    if name is None and isinstance(node.target, torch._ops.OpOverloadPacket):
        name = node.target._qualified_op_name
    return name in ('aten::_cast_Half', 'aten::to', 'aten::_to_copy', 'aten::type_as', 'prims::convert_element_type')


def explicit_narrowings(gm):
    """Yield low-precision storage boundaries with a potentially observable rounding."""
    def value(node):
        if isinstance(node, fx.Node):
            return node.meta.get('example_value', node.meta.get('val'))

    for module in gm.modules():
        if not isinstance(module, fx.GraphModule):
            continue
        for node in module.graph.nodes:
            if not node.users or not _cast(node):
                continue
            if node.target == 'new_tensor':
                source = value(node.args[1] if len(node.args) > 1 else node.kwargs.get('data'))
            elif node.target in (torch.as_tensor, torch.asarray, torch.tensor):
                source = value(node.args[0] if node.args else node.kwargs.get('data', node.kwargs.get('obj')))
            else:
                source = value(node.args[0] if node.args else node.kwargs.get('self', node.kwargs.get('input')))
            result = value(node)
            if (not isinstance(source, torch.Tensor) or not isinstance(result, torch.Tensor)
                    or result.dtype not in (torch.float16, torch.bfloat16) or source.dtype == result.dtype
                    or source.dtype in (torch.bool, torch.int8, torch.uint8)
                    or source.device != result.device or result.layout != torch.strided or source.layout != torch.strided):
                continue
            yield module, node


def protect_explicit_rounding(gm):
    """Operate on the private graph, after any approved island rewrite."""
    changed = set()
    for module, node in list(explicit_narrowings(gm)):
        users = tuple(user for user in node.users if not user.meta.get('f06_storage_round'))
        if users:
            # A dtype-changing cast creates fresh storage. Keep the original
            # device, memory-format and copy request in the source operation.
            with module.graph.inserting_after(node):
                marker = module.graph.call_function(_rounding_op(), (node,))
            marker.meta = dict(node.meta, f06_storage_round=True)
            for user in users:
                user.replace_input_with(node, marker)
            changed.add(module)
    for module in changed:
        module.graph.lint()
        module.recompile()


def protected_promotion_sites(gm, regions):
    """Promotion may erase a cast only if every internal observer is an approved island edge."""
    allowed_edges = set()
    cast_names = set()
    for region in regions:
        for seam in region['removed_rounding_edges']:
            chain = seam['casts'] + [seam['consumer']]
            cast_names.update(seam['casts'])
            allowed_edges.update(zip(chain, chain[1:]))
    from functools import cache

    @cache
    def approved_users(node):
        return all((node.name, user.name) in allowed_edges
                   and (user.name not in cast_names or approved_users(user)) for user in node.users)

    protected = []
    for module, node in explicit_narrowings(gm):
        # promote_whole_graph restores a terminal output's declared storage.
        if all(user.op == 'output' for user in node.users):
            continue
        if module is not gm or not approved_users(node):
            protected.append(node.name)
    return protected


def remove_compiler_rounding_markers(gm):
    """Called exclusively on a licensed whole-FP32 alternative, before promotion."""
    for module in gm.modules():
        if not isinstance(module, fx.GraphModule):
            continue
        for node in list(module.graph.nodes):
            if node.meta.get('f06_storage_round') and node.target == _rounding_op():
                node.replace_all_uses_with(node.args[0])
                module.graph.erase_node(node)
        module.recompile()


@lru_cache(None)
def _rounding_op():
    from torch._inductor import lowering
    from torch._inductor.virtualized import ops

    @torch.library.custom_op('flagtree_p800::retain_storage_round', mutates_args=())
    def round_value(value: torch.Tensor) -> torch.Tensor:
        return value.clone(memory_format=torch.preserve_format)

    @round_value.register_fake
    def fake(value):
        return torch.empty_like(value, memory_format=torch.preserve_format)

    round_value.register_autograd(lambda ctx, grad: grad)
    target = round_value._opoverload

    @lowering.register_lowering(target, type_promotion_kind=None)
    def lower(value):
        if value.get_device().type != 'cuda':
            # The Torch 2.9 CPU vector backend does not support the Triton
            # storage-type cast flag. Materializing the narrow input preserves
            # rounding and special values in that backend as well.
            return lowering.fallback_handler(target, add_to_fallback_set=False)(value)
        dtype = value.get_dtype()

        def round_in_registers(x):
            narrowed = ops.to_dtype(x, dtype, use_compute_types=False)
            return ops.to_dtype(narrowed, dtype)

        return lowering.make_pointwise(round_in_registers, override_return_dtype=dtype)(value)

    return target
