"""Keep P800 embedding lookups in the checked ATen kernel (M04)."""
import torch
from torch import fx
from torch.nn import functional as F


def _checked_target():
    from torch._inductor.lowering import lowerings
    from ._operator_precision import _REGISTRATION_LOCK, _lower_direct, _native_schema

    native = torch.ops.aten.embedding.default
    with _REGISTRATION_LOCK:
        target = _native_schema(native)
        if target not in lowerings:
            _lower_direct(target, native)
    return target


def _compile_embeddings(gm, example_inputs, **kwargs):
    from torch._inductor.compile_fx import compile_fx_inner
    from ._p800_inductor_gelu import _on_p800

    for module in gm.modules():
        if not isinstance(module, fx.GraphModule):
            continue
        changed = False
        for node in module.graph.nodes:
            if node.op != 'call_function' or node.target is not torch.ops.aten.embedding.default:
                continue
            result = node.meta.get('val')
            if isinstance(result, torch.Tensor) and result.device.type == 'cuda' and _on_p800(result.device):
                node.target = _checked_target()
                changed = True
        if changed:
            module.recompile()
    return compile_fx_inner(gm, example_inputs, **kwargs)


def embedding_compile_options(gm):
    """Use the normal AOT decomposition, then bind just the final lookup."""
    targets = (F.embedding, torch.embedding, torch.ops.aten.embedding, torch.ops.aten.embedding.default)
    for module in gm.modules():
        if isinstance(module, torch.nn.Embedding):
            return {'inner_compile': _compile_embeddings}
        if isinstance(module, fx.GraphModule) and any(
            n.op == 'call_function' and n.target in targets for n in module.graph.nodes
        ):
            return {'inner_compile': _compile_embeddings}
    return {}
