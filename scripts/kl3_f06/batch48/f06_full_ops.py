"""Lossless AOT vocabulary. No cost, hardware policy or choice is consulted here."""
import torch

aten = torch.ops.aten
F = torch.nn.functional


@torch.library.custom_op("f06_logical::norm", mutates_args=())
def _norm(x: torch.Tensor, shape: list[int], w: torch.Tensor | None, b: torch.Tensor | None,
          eps: float) -> torch.Tensor:
    return F.layer_norm(x, shape, w, b, eps)


@_norm.register_fake
def _norm_fake(x, shape, w, b, eps):
    return F.layer_norm(x, shape, w, b, eps)


@torch.library.custom_op("f06_logical::linear", mutates_args=())
def _linear(x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None) -> torch.Tensor:
    return F.linear(x, w, b)


@_linear.register_fake
def _linear_fake(x, w, b):
    return F.linear(x, w, b)


@torch.library.custom_op("f06_logical::gelu", mutates_args=())
def _gelu(x: torch.Tensor, mode: str) -> torch.Tensor:
    return F.gelu(x, approximate=mode)


@_gelu.register_fake
def _gelu_fake(x, mode):
    return F.gelu(x, approximate=mode)


@torch.library.custom_op("f06_logical::attention", mutates_args=())
def _attention(q: torch.Tensor, k: torch.Tensor, v: torch.Tensor, mask: torch.Tensor | None,
               dropout: float, causal: bool, scale: float | None, gqa: bool) -> torch.Tensor:
    return F.scaled_dot_product_attention(q, k, v, mask, dropout, causal, scale=scale, enable_gqa=gqa)


@_attention.register_fake
def _attention_fake(q, k, v, mask, dropout, causal, scale, gqa):
    return F.scaled_dot_product_attention(q, k, v, mask, dropout, causal, scale=scale, enable_gqa=gqa)


@torch.library.custom_op("f06_logical::softmax", mutates_args=())
def _softmax(x: torch.Tensor, dim: int) -> torch.Tensor:
    return torch.softmax(x, dim)


@_softmax.register_fake
def _softmax_fake(x, dim):
    return torch.softmax(x, dim)


softmax = torch.ops.f06_logical.softmax.default
norm = torch.ops.f06_logical.norm.default
projection = torch.ops.f06_logical.linear.default
gelu = torch.ops.f06_logical.gelu.default
attention = torch.ops.f06_logical.attention.default


def retain(gm):
    from f06_ir_lowering import value
    from triton.experimental.graph_fusion._p800_softmax_schema import softmax_args
    if torch.is_autocast_enabled("cuda"):
        raise ValueError("Autocast must have explicit arithmetic boundaries")
    changed = False
    for n in gm.graph.nodes:
        soft = softmax_args(n)
        if soft is not None:
            n.op, n.target, n.args, n.kwargs = "call_function", softmax, tuple(soft), {}
            changed = True
            continue
        if n.op != "call_function":
            continue
        fn = n.target
        if fn in (F.layer_norm, aten.layer_norm.default, torch.layer_norm):
            fields = ["input", "normalized_shape", "weight", "bias", "eps", "cudnn_enable"]
            op, defaults = norm, (None, None, 1.e-5, torch.backends.cudnn.enabled)
        elif fn in (F.gelu, aten.gelu.default):
            fields, op, defaults = ["input", "approximate"], gelu, ("none",)
        elif fn in (F.linear, aten.linear.default):
            fields, op, defaults = ["input", "weight", "bias"], projection, (None,)
        elif fn in (F.scaled_dot_product_attention, aten.scaled_dot_product_attention.default):
            fields = ["query", "key", "value", "attn_mask", "dropout_p", "is_causal", "scale", "enable_gqa"]
            op, defaults = attention, (None, 0., False, None, False)
        else:
            continue
        if len(n.args) > len(fields) or set(n.kwargs)-set(fields):
            continue
        params = dict(zip(fields[-len(defaults):], defaults))
        params.update(zip(fields, n.args))
        params.update(n.kwargs)
        if not all(k in params for k in fields):
            continue
        args = [params[k] for k in fields]
        if op is norm:
            if (not isinstance(args[1], (tuple, list)) or not all(type(v) is int for v in args[1])
                    or type(args[4]) not in (float, int) or args[5] is not torch.backends.cudnn.enabled):
                continue
            args[1] = list(args[1])
            args[4] = float(args[4])
            args.pop()
        if op is attention:
            if (args[4] != 0 or type(args[5]) is not bool or type(args[7]) is not bool
                    or args[6] is not None and type(args[6]) not in (int, float)):
                continue
            args[4] = 0.
        if not isinstance(value(n), torch.Tensor):
            continue
        n.target, n.args, n.kwargs = op, tuple(args), {}
        changed = True
    if changed:
        gm.graph.lint()
        gm.recompile()
