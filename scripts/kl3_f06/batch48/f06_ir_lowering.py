"""Inference-only operator choices for the external P800 Inductor backend."""
from contextlib import contextmanager
import math
import struct
from threading import get_ident
from unittest.mock import patch

import torch
from torch.fx import Node

aten = torch.ops.aten
SDPA = aten._scaled_dot_product_efficient_attention.default
_PURE = frozenset((
    aten.view.default, aten.expand.default, aten.slice.Tensor, aten.unsqueeze.default,
    aten.clone.default, aten._unsafe_view.default, aten.alias.default, aten.scalar_tensor.default,
    aten.reshape.default, aten.full.default, torch.ops.prims.broadcast_in_dim.default,
    aten.permute.default, aten.constant_pad_nd.default, aten.where.self,
    aten._to_copy.default, aten.add.Tensor, aten.mul.Tensor, aten.sub.Tensor,
    aten.ne.Scalar, aten.ne.Tensor, aten.lt.Tensor, aten.tril.default, aten.triu.default,
    aten.bitwise_not.default, aten.masked_fill.Scalar, torch.ops.prims.iota.default,
    aten.rsub.Scalar, aten.mul.Scalar, aten.sub.Scalar, aten.eq.Scalar,
    torch.ops.prims.convert_element_type.default,
))


def value(node):
    if isinstance(node, Node):
        return node.meta.get("val", node.meta.get("example_value"))
    return node


def expr(x):
    return x.node.expr if isinstance(x, torch.SymInt) else x


def format_key(x):
    return (x.device, x.dtype, tuple(map(expr, x.shape)), tuple(map(expr, x.stride())),
            expr(x.storage_offset()), x.is_neg(), x.is_conj())


def mask_key(item, memo):
    """Never merge distinct opaque leaves, RNG nodes or different broadcasts."""
    if isinstance(item, Node):
        if item not in memo:
            v = value(item)
            if (item.op == "call_function" and item.target in _PURE
                    and isinstance(v, torch.Tensor) and v.layout == torch.strided):
                memo[item] = (item.target, format_key(v), mask_key(item.args, memo),
                              mask_key(item.kwargs, memo))
            elif isinstance(v, torch.SymInt):
                # AOT may issue separate symbolic size, padding and slice nodes.
                memo[item] = (torch.SymInt, expr(v))
            else:
                memo[item] = item
        return memo[item]
    if isinstance(item, (tuple, list)):
        return type(item), tuple(mask_key(x, memo) for x in item)
    if isinstance(item, dict):
        return tuple((k, mask_key(v, memo)) for k, v in sorted(item.items()))
    if isinstance(item, float):
        return float, struct.pack("!d", item)
    if isinstance(item, (int, str, torch.SymInt, torch.dtype, torch.device, type(None))):
        return type(item), expr(item)
    return type(item), id(item)


def readonly(graph):
    for n in graph.nodes:
        if n.op in ("placeholder", "output", "get_attr"):
            continue
        schema = getattr(n.target, "_schema", None)
        if n.op != "call_function" or (schema.is_mutable if schema else n.is_impure()):
            return False
    return True


def share_bias(original, report):
    # The map lives only for GraphLowering. Cache IR producers, never tensors.
    from torch._inductor.virtualized import V
    from torch._inductor.ir import TensorBox
    contexts = {}
    thread = get_ident()

    def layout(node, *args, **kwargs):
        if (get_ident() != thread or len(args) < 4 or len(node.args) < 4
                or not isinstance(args[3], TensorBox) or node.target != SDPA):
            return original(node, *args, **kwargs)
        mask = node.args[3]
        v = value(mask)
        if (not isinstance(mask, Node) or not isinstance(v, torch.Tensor) or v.ndim != 4
                or not v.is_cuda or not v.is_floating_point() or v.layout != torch.strided):
            return original(node, *args, **kwargs)
        ctx = (V.graph, node.graph)
        if ctx not in contexts:
            contexts[ctx] = readonly(node.graph), {}, {}
        safe, memo, cache = contexts[ctx]
        report["sdpa"] += 1
        if not safe:
            report["mutable_graph"] += 1
            return original(node, *args, **kwargs)
        key = (mask_key(mask, memo), format_key(v), tuple(args[3].get_size()))
        if len(cache) < 2 and key not in cache:
            report.setdefault("mask_ir", []).append(str(key)[:1600])
        if key not in cache:
            operands, opts = original(node, *args, **kwargs)
            aligned = operands[3]
            if isinstance(aligned, TensorBox):
                aligned.realize()
            cache[key] = aligned
            report["materialized"] += 1
            return operands, opts
        # Run every stock layout constraint on Q, K, V and all remaining args.
        other, opts = original(node, *args[:3], None, *args[4:], **kwargs)
        report["shared"] += 1
        return (*other[:3], cache[key], *other[4:]), opts
    return layout


def eligible(t):
    return (isinstance(t, torch.Tensor) and t.is_cuda and t.layout == torch.strided
            and t.dtype in (torch.float32, torch.float16)
            and not t.is_conj() and not t.is_neg()
            and not (torch.is_grad_enabled() and t.requires_grad))


def compact_attention(gm, report):
    """Keep the compact broadcast operand at the public SDPA boundary.

    AOT can otherwise pad, slice and expand it independently at every use.
    Emit an Inductor fallback with a declared output layout. The backend still
    lowers every consumer, computes last use and owns the buffers.
    """
    import vendor_sdpa
    names = ("query", "key", "value", "attn_mask", "dropout_p", "is_causal")
    changed = False
    for n in gm.graph.nodes:
        if n.op != "call_function" or n.target not in (
                vendor_sdpa._native, aten.scaled_dot_product_attention.default,
                aten.scaled_dot_product_attention):
            continue
        if len(n.args) > len(names) or set(n.kwargs).intersection(names[:len(n.args)]):
            continue
        p = dict(zip(names, n.args), **n.kwargs)
        if set(p) - set(names) - {"scale", "enable_gqa"} or not set(names[:4]) <= set(p):
            continue
        q, k, v, mask = (p[x] for x in names[:4])
        report["masked_sites"] += 1
        drop, scale = p.get("dropout_p", 0.), p.get("scale")
        if (not all(isinstance(x, Node) for x in (q, k, v, mask))
                or p.get("is_causal", False) is not False or p.get("enable_gqa", False) is not False
                or type(drop) not in (int, float) or drop != 0.
                or (scale is not None and (type(scale) not in (int, float) or not math.isfinite(scale)))):
            continue
        a, b, c, m = map(value, (q, k, v, mask))
        if (not all(eligible(x) and x.ndim == 4 and not x.requires_grad for x in (a, b, c, m))
                or any(x.dtype != a.dtype or x.device != a.device for x in (b, c, m))
                or any(tuple(map(expr, x.shape[:2])) != tuple(map(expr, a.shape[:2])) for x in (b, c))
                or expr(a.size(-1)) != expr(b.size(-1)) or expr(b.size(-2)) != expr(c.size(-2))
                or expr(m.size(-1)) != expr(b.size(-2)) or expr(m.stride(-1)) != 1):
            continue
        # Only select compact masks for a provable repeated/broadcast axis.
        if not (expr(m.size(-2)) == 1 or expr(m.stride(-2)) == 0
                or (len(mask.users) > 1 and (expr(m.size(1)) == 1 or expr(m.stride(1)) == 0))):
            continue
        n.target = torch.ops.kl3_f06.vendor_sdpa.default
        n.args = (q, k, v, mask, 0.0, False, None if scale is None else float(scale), False)
        n.kwargs = {}
        report["compact"] += 1
        changed = True
    return changed


def explicit_scores(gm, report):
    """Reuse the existing FP32 score lowering for symbolic last-axis softmax.

    For symbolic extents its lowering emits ordinary ATen scale/add/softmax
    operations. No static row kernel or shape-specialized launch is requested.
    """
    import operator
    from triton.experimental.graph_fusion import _p800_attention_layout  # noqa: F401
    from triton.experimental.graph_fusion._p800_model_schedule import short_softmax_revision
    from triton.experimental.graph_fusion._p800_softmax_schema import softmax_args

    def binary(n, targets):
        return (isinstance(n, Node) and n.op == "call_function" and n.target in targets
                and len(n.args) == 2 and not n.kwargs and len(n.users) == 1)

    def fits(x, shape):
        return (1 <= x.ndim <= len(shape) and all(
            expr(i) in (1, expr(j)) for i, j in zip(reversed(x.shape), reversed(shape))))

    report["score_boundaries"] = 0
    revision = None
    for soft in list(gm.graph.nodes):
        args = softmax_args(soft)
        if args is None or args[1] not in (-1, 3):
            continue
        add = args[0]
        if not binary(add, (operator.add, torch.add, aten.add.Tensor)):
            continue
        # Both producers are private and adjacent to their only user. No
        # mutation or opaque call can intervene before the last mask read.
        if add.next is not soft:
            continue
        scaled, mask = add.args
        multiply = binary(scaled, (operator.mul, torch.mul, aten.mul.Scalar))
        if not multiply and not binary(scaled, (operator.truediv, torch.div, aten.div.Scalar)):
            continue
        if scaled.next is not add:
            continue
        score, scale = scaled.args
        if (not binary(score, (operator.matmul, torch.matmul, aten.matmul.default))
                or not isinstance(mask, Node) or type(scale) not in (float, int)
                or abs(scale) > 2**53 or not math.isfinite(scale) or not multiply and scale == 0):
            continue
        t = value(score)
        if not (eligible(t) and t.ndim == 4 and any(isinstance(i, torch.SymInt) for i in t.shape)
                and t.dtype == torch.float32 and t.is_contiguous()):
            continue
        if not all(eligible(v) and v.dtype == t.dtype and v.device == t.device
                   for v in map(value, (mask, scaled, add, soft, *score.args))):
            continue
        if (not fits(value(mask), t.shape)
                or any(format_key(value(n)) != format_key(t) for n in (scaled, add, soft))):
            continue
        if revision is None:
            revision = short_softmax_revision()
        soft.op = "call_function"
        soft.target = torch.ops.flagtree_p800.model_attention_probs.default
        soft.args = (score, float(scale), mask, None, revision, multiply)
        soft.kwargs = {}
        gm.graph.erase_node(add)
        gm.graph.erase_node(scaled)
        report["score_boundaries"] += 1
    return bool(report["score_boundaries"])


def block_copies(graph, report):
    """Keep already-required dense transpose copies off scalar gather paths."""
    from torch._prims_common import is_non_overlapping_and_dense
    from triton.experimental.graph_fusion import _p800_model_schedule  # noqa: F401
    report["block_copies"] = 0
    for n in graph.nodes:
        if (n.op != "call_function" or n.target is not aten.clone.default
                or len(n.args) != 1 or dict(n.kwargs) != {"memory_format": torch.contiguous_format}):
            continue
        src, dest = value(n.args[0]), value(n)
        if (not eligible(src) or not eligible(dest) or src.dtype != torch.float32
                or dest.dtype != src.dtype or dest.device != src.device
                or src.ndim != 4 or src.is_contiguous() or not dest.is_contiguous()
                or tuple(map(expr, src.shape)) != tuple(map(expr, dest.shape))
                or not any(isinstance(i, torch.SymInt) for i in src.shape)
                or not is_non_overlapping_and_dense(src)):
            continue
        n.target = torch.ops.flagtree_p800.model_contiguous.default
        n.kwargs = {}
        report["block_copies"] += 1


def preserve(gm, report, rates):
    """Keep eligible op boundaries visible to AOT. No hand-written forward."""
    from triton.experimental.graph_fusion import _p800_model_layernorm as ops
    from f06_ir_resources import norm_decision
    if ops.has_cuda_autocast(gm.graph, ignore_disabled=True) or torch.is_autocast_enabled("cuda"):
        return
    changed = compact_attention(gm, report)
    changed |= explicit_scores(gm, report)
    for node, kw in list(ops.vendor_norm_sites(gm)):
        x, shape = value(kw["input"]), kw["normalized_shape"]
        weight, bias, eps = kw.get("weight"), kw.get("bias"), kw.get("eps", 1e-5)
        if (not eligible(x) or not isinstance(shape, (tuple, list)) or len(shape) != 1
                or type(shape[0]) is not int or shape[0] <= 0 or not x.ndim
                or expr(x.shape[-1]) != shape[0] or expr(x.stride(-1)) != 1
                or type(eps) not in (float, int) or not math.isfinite(eps) or eps < 0
                or kw.get("cudnn_enable", torch.backends.cudnn.enabled) is not torch.backends.cudnn.enabled):
            continue
        if any(not eligible(t) or t.dtype != x.dtype or t.device != x.device
               or tuple(map(expr, t.shape)) != tuple(shape) or not t.is_contiguous()
               for t in map(value, (weight, bias)) if t is not None):
            continue
        choice = norm_decision(shape[0], x.element_size(), rates)
        report["norm"].append(choice)
        if choice["native"]:
            if "pipeline" in report:
                from f06_pipe_ir import norm_marker
                node.target = norm_marker
            else:
                node.target = torch.ops.flagtree_p800.vendor_layernorm.default
            node.args = (kw["input"], list(shape), weight, bias, float(eps))
            node.kwargs = {}
            changed = True
    for node, (source, approximate) in list(ops.vendor_gelu_sites(gm)):
        t = value(source)
        if (approximate != "none" or not eligible(t) or t.dtype != torch.float32
                or not isinstance(source, Node) or len(source.users) != 1
                or source.target not in (torch.nn.functional.linear, aten.linear.default,
                                         aten.addmm.default, aten.linear)):
            continue
        node.target = torch.ops.flagtree_p800.vendor_gelu.default
        node.args, node.kwargs = (source, "none"), {}
        report["exact"] += 1
        changed = True
    if changed:
        gm.graph.lint()
        gm.recompile()


def epilogue(node, marker):
    while len(node.users) == 1:
        user = next(iter(node.users))
        if user.op != "call_function" or not user.args or user.args[0] is not node:
            break
        if user.target in (aten.view.default, aten.reshape.default, aten._unsafe_view.default):
            node = user
            continue
        if ((user.target is marker and user.args[1:] == ("none",) and not user.kwargs)
                or (user.target is aten.gelu.default and len(user.args) == 1
                    and dict(user.kwargs) in ({}, {"approximate": "none"}))):
            return user
        break
    return None


def linear(node):
    if (node.op != "call_function" or node.target is not aten.addmm.default or len(node.args) != 3
            or set(node.kwargs) - {"alpha", "beta"}
            or any(type(x) not in (float, int) or x != 1 for x in node.kwargs.values())):
        return None
    b, x, wt = node.args
    if not isinstance(wt, Node) or wt.op != "call_function" or wt.kwargs:
        return None
    if not (wt.target is aten.t.default or
            (wt.target is aten.permute.default and tuple(wt.args[1]) == (1, 0))):
        return None
    w = wt.args[0]
    a, weight, bias = map(value, (x, w, b))
    if (not all(map(eligible, (a, weight, bias))) or a.ndim != 2 or weight.ndim != 2
            or bias.ndim != 1 or a.dtype != weight.dtype or a.dtype != bias.dtype
            or a.device != weight.device or a.device != bias.device
            or expr(weight.shape[1]) != expr(a.shape[1]) or expr(bias.shape[0]) != expr(weight.shape[0])
            or not all(t.is_contiguous() for t in (a, weight, bias))):
        return None
    return x, w, b


def share_custom_masks(graph, report):
    """Share an aligned read of a composite bias, including padding plus causal bias."""
    readers = {"kl3_f06.vendor_sdpa.default", "kl3_f06.attention.default"}
    if not readonly(graph):
        return
    seen, memo = {}, {}
    for n in graph.nodes:
        if n.op != "call_function" or str(n.target) not in readers or len(n.args) < 4:
            continue
        mask = n.args[3]
        data = value(mask)
        if (not isinstance(mask, Node) or mask.op != "call_function" or not eligible(data)
                or data.ndim != 4 or not data.is_contiguous() or data.storage_offset() != 0
                or any(u.op != "call_function" or str(u.target) not in readers
                       or len(u.args) < 4 or u.args[3] is not mask for u in mask.users)):
            continue
        key = (format_key(data), mask_key(mask, memo))
        first = seen.setdefault(key, mask)
        if first is not mask:
            n.update_arg(3, first)
        if len(first.users) > 1:
            first.meta["inductor_realize_to_strides"] = True
    report["shared_inputs"] = [dict(users=len(k.users), dtype=str(value(k).dtype),
                                    expression=str(k.target)) for k in seen.values() if len(k.users) > 1]
    graph.lint()


def post_grad(graph, report):
    # This is Inductor's post-AOT ATen graph, before the pass that splits addmm.
    # The external choice's lowering computes a symbolic FixedLayout and binds
    # the existing checked implementation. Inductor owns storage and lifetime.
    marker = torch.ops.flagtree_p800.vendor_gelu.default
    if readonly(graph):
        block_copies(graph, report)
        for node in list(graph.nodes):
            operands = linear(node)
            if operands is None:
                continue
            activate = epilogue(node, marker) if value(operands[0]).dtype == torch.float32 else None
            if "pipeline" in report:
                from f06_pipe_ir import project_marker
                node.target = project_marker
            else:
                node.target = torch.ops.kl3_f06.extent_linear.default
            node.args, node.kwargs = (*operands, activate is not None), {}
            report["gelu" if activate is not None else "bias"] += 1
            if activate is not None:
                activate.replace_all_uses_with(activate.args[0])
                graph.erase_node(activate)
    # AOT preservation of exact GELU does not force the SDK on an unmatched site.
    for node in graph.nodes:
        if node.op == "call_function" and node.target is marker:
            node.target, node.args, node.kwargs = aten.gelu.default, (node.args[0],), {}
    graph.lint()


def attention_check(check, report):
    # Only the explicit Q/K/V contraction + softmax pattern can take this path.
    # A public SDPA op is already an op and has no such decomposition to veto.
    def guard(match):
        tensors = tuple(value(match.kwargs.get(k)) for k in ("query", "key", "value"))
        if (all(isinstance(t, torch.Tensor) and t.is_cuda and t.dtype == torch.float32
                for t in tensors)
                and any(n.target is aten.bmm.default for n in match.nodes)):
            report["preserved_fp32"] += 1
            return False
        return check(match)
    return guard


@contextmanager
def preserve_fp32_attention(report):
    """Filter Inductor joint replacements, with no persistent pattern registration."""
    from contextlib import ExitStack
    from copy import copy
    from dataclasses import replace
    from torch._inductor.fx_passes import joint_graph
    from torch._inductor.pattern_matcher import ReplacementPatternEntry

    owner = get_ident()
    report["preserved_fp32"] = 0

    def scoped(patterns):
        original = patterns.apply

        def apply(*args, **kwargs):
            if get_ident() != owner:
                return original(*args, **kwargs)
            # lazy_init has completed when the pass runs. Reuse the current
            # registry and the native matcher, including all mutation checks.
            local = copy(patterns)
            local.patterns = patterns.patterns.copy()
            for key, entries in patterns.patterns.items():
                local.patterns[key] = [
                    replace(e, extra_check=attention_check(e.extra_check, report))
                    if isinstance(e, ReplacementPatternEntry) else e for e in entries
                ]
            return type(patterns).apply(local, *args, **kwargs)
        return apply

    with ExitStack() as stack:
        for patterns in joint_graph.pass_patterns:
            stack.enter_context(patch.object(patterns, "apply", scoped(patterns)))
        yield


@contextmanager
def lowering(audit, rates):
    from torch._inductor import config, lowering as ir
    import row_fusion  # noqa: F401  Registers the existing extern choice, never calls fuse().
    from triton.experimental.graph_fusion import _model_inductor as ind
    from triton.experimental.graph_fusion import _p800_model_layernorm  # noqa: F401
    report = dict(norm=[], exact=0, compact=0, masked_sites=0, bias=0, gelu=0, sdpa=0, mutable_graph=0, materialized=0, shared=0)
    audit.append(report)
    parent, expose = config.post_grad_custom_pre_pass, ind.expose_linear
    prior_post = config.post_grad_custom_post_pass
    previous = ir.maybe_layout_constraints(SDPA)
    owner = get_ident()

    def boundary(gm):
        result = expose(gm)
        if owner == get_ident():
            preserve(gm, report, rates)
        return result

    def before(graph):
        if parent:
            parent(graph)
        if owner == get_ident():
            post_grad(graph, report)

    def after(graph):
        if prior_post:
            prior_post(graph)
        if owner == get_ident():
            share_custom_masks(graph, report)

    mapping = ir._maybe_layout_constraints
    if previous is None or mapping.get(SDPA) is not previous:
        raise RuntimeError("Unrecognized SDPA constraint")
    from contextlib import nullcontext
    from f06_total_plan import alternative
    import os
    scope = nullcontext()
    if os.environ.get("F06_IR_PIPELINE", "0") != "0":
        from f06_pipe_ir import enabled, planning
        if enabled():
            scope = planning(report, rates, alternative.get())
    with scope, preserve_fp32_attention(report), patch.object(ind, "expose_linear", boundary), config.patch(
            post_grad_custom_pre_pass=before, post_grad_custom_post_pass=after):
        mapping[SDPA] = share_bias(previous, report)
        try:
            yield
        finally:
            mapping[SDPA] = previous
