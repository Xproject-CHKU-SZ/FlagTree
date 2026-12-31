"""Resolve a sealed cover using Inductor's native layout and code generation."""
from collections import Counter
from unittest.mock import patch

import torch
from torch._inductor import ir
from torch._inductor.lowering import fallback_handler, view
import f06_full_ops as logical

aten = torch.ops.aten


def bind(op, *args, **kwargs):
    return fallback_handler(op, add_to_fallback_set=False)(*args, **kwargs)


def project(kind, x, w, b):
    activated = kind == "sdk_linear_gelu"
    if kind in ("aten_mm", "inductor") or x.get_device().type != "cuda":
        out = bind(aten.linear.default, x, w, b)
        if activated:
            out = bind(aten.gelu.default, out, approximate="none")
        return out
    if kind not in ("ft_linear", "sdk_linear", "sdk_linear_gelu"):
        raise ValueError("Invalid projection region")
    # Only this pass can construct an ExternKernelChoice. The checked writer
    # retains the output-shape, actual operand and replay guards.
    from row_fusion import lower_linear
    shape = list(x.get_size())
    matrix = view(x, [-1, shape[-1]]) if len(shape) != 2 else x
    out = lower_linear(matrix, w, b, activated)
    return view(out, shape[:-1]+[w.get_size()[0]]) if len(shape) != 2 else out


def row(kind, op, operands, w, b, eps):
    dual = kind.endswith("_pair")
    a, c = operands
    if a.get_device().type == "cpu":
        t = bind({"add": aten.add.Tensor, "mul": aten.mul.Tensor, "sub": aten.sub.Tensor}[op], a, c)
        y = bind(aten.layer_norm.default, t, list(w.get_size()), w, b, eps, torch.backends.cudnn.enabled)
        return (y, t) if dual else y
    a, c, w, b = [ir.ExternKernel.require_contiguous(t) for t in (a, c, w, b)]
    if kind.startswith("cluster"):
        from row_fusion import lower_norm
        if op != "add":
            raise ValueError("Unsupported row producer")
        if dual:
            return bind(torch.ops.kl3_f06.extent_pair.default, a, c, w, b, eps)
        return lower_norm(a, c, w, b, eps)
    # Both schedules have exactly this ABI. Calibrate them together only
    # after choosing the region. Warm preflight freezes the executable.
    import f06_pipe_ir  # register the guarded custom ops
    ops = torch.ops.f06_deferred
    return bind(ops.map_norm_pair.default if dual else ops.map_norm.default,
                a, c, w, b, eps, {"add": 0, "sub": 1, "mul": 2}[op])


def emit(graph, inputs, run, draft, selected, phase):
    audit = phase["full"]
    if audit["trace"][-1]["phase"] != "global_cover" or len(selected) != len(draft.order):
        raise RuntimeError("Incomplete binding decision")
    if tuple(graph.module.graph.nodes)[:-1] != draft.order:
        raise ValueError("Source graph changed since planning")
    lookup = {n: i for i, n in enumerate(draft.order)}
    original = graph.call_function
    delayed, counts = {}, Counter()
    audit["trace"].append(dict(phase="materialize", digest=audit['selected']['cover']))

    def call(target, args, kwargs):
        i = lookup[graph.current_node]
        choice = selected[i]
        group, kind = choice.nodes, choice.kind
        if kind.startswith("expr_"):
            if draft.results[graph.current_node].get_device().type == "cuda":
                from f06_edge_emit import materialize
                return materialize(graph, draft, i, args, group, delayed, counts)
            # Exercise the original arithmetic on other targets.
            if target is logical.norm:
                return bind(aten.layer_norm.default, *args, torch.backends.cudnn.enabled)
            if target is logical.projection:
                return project("aten_mm", *args)
            return original(target, args, kwargs)
        if kind == "native_copy":
            if (target is not aten.clone.default or len(args) != 1
                    or kwargs != {"memory_format": torch.contiguous_format}
                    or args[0].get_dtype() != torch.float16):
                raise ValueError("Unexpected native copy boundary")
            counts[kind] += 1
            return bind(target, *args, **kwargs)
        if kind == "block_copy":
            from triton.experimental.graph_fusion import _p800_model_schedule  # registration
            counts[kind] += 1
            return original(torch.ops.flagtree_p800.model_contiguous.default, (args[0],), {})
        if kind == "masked_softmax":
            if i == group[0]:
                delayed[i] = args[0]
            elif i == group[1]:
                delayed[i] = args[1]
            else:
                scores = delayed.pop(group[0])
                mask = delayed.pop(group[1])
                if scores.get_device().type == "cuda":
                    from triton.experimental.graph_fusion._p800_model_schedule import short_softmax_revision
                    counts[kind] += 1
                    scale, multiply = draft.values[group[0]].attrs
                    return original(torch.ops.flagtree_p800.model_attention_probs.default,
                                    (scores, scale, mask, None, short_softmax_revision(), multiply), {})
        if target is logical.softmax:
            return bind(aten._softmax.default, args[0], args[1], False)
        if target is logical.projection:
            counts[kind] += 1
            return project(kind, *args)
        if target is logical.gelu:
            if kind == "sdk_linear_gelu":
                if group[-1] != i:
                    raise ValueError("Wrong epilogue position")
                return args[0]
            return bind(aten.gelu.default, args[0], approximate=args[1])
        if target is logical.attention:
            counts[kind] += 1
            if kind == "sdpa" and args[0].get_device().type == "cuda":
                import vendor_sdpa  # registers the physical implementation
                return bind(torch.ops.kl3_f06.vendor_sdpa.default, *args)
            return bind(aten.scaled_dot_product_attention.default, *args[:6],
                        scale=args[6], enable_gqa=args[7])
        if target is logical.norm:
            counts[kind] += 1
            x, dims, w, b, eps = args
            if len(group) == 1:
                return bind(aten.layer_norm.default, x, dims, w, b, eps, torch.backends.cudnn.enabled)
            source = draft.order[group[0]]
            if graph.env.get(source) is not x or group[-1] != i:
                raise ValueError("Stale IR edge")
            out = row(kind, draft.values[group[0]].op, delayed.pop(group[0]), w, b, eps)
            if kind.endswith("_pair"):
                out, residual = out
                graph.env[source] = residual
            return out
        if len(group) > 1 and group[0] == i and kind.startswith(("packed", "cluster", "pipeline")):
            delayed[i] = args
        return original(target, args, kwargs)

    with patch.object(graph, "call_function", call):
        result = run(graph, *inputs)
    if delayed or not graph.graph_outputs:
        raise RuntimeError("Unresolved region in emitted IR")
    audit["emitted"] = dict(counts)
    audit["trace"].append(dict(phase="scheduled_input", outputs=len(graph.graph_outputs)))
    return result
