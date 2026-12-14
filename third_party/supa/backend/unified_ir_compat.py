"""Opt-in compatibility for saved Core ATen programs on Biren SUPA.

The generic PT2 artifact is never edited in-place. Callers explicitly create a
compatibility session around eager or compiled execution. Only AV BMM nodes
identified from the saved graph are materialized into fresh device storage;
QK and unrelated BMM nodes are left untouched. Mask casts are moved ahead of
rank-expanding views and the ExportedProgram is validated before use.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, Iterator

import torch
from torch.fx import Node
from torch.fx.experimental.symbolic_shapes import statically_known_true, sym_eq

RULE_VERSION = "supa-unified-ir-compat-v1"
aten = torch.ops.aten


def _chain(node: Any, ops: tuple[Any, ...]) -> bool:
    for op in ops:
        if not isinstance(node, Node) or node.op != "call_function" or node.target != op:
            return False
        node = node.args[0]
    return True


def _is_av_bmm(node: Node) -> bool:
    """Return true only for softmax-probability x Value BMM."""
    if node.target != aten.bmm.default or len(node.args) != 2 or node.kwargs:
        return False
    left, right = node.args
    if not _chain(left, (aten.view.default, aten.expand.default, aten.clone.default, aten._softmax.default)):
        return False
    if not _chain(right, (aten.view.default, aten.clone.default, aten.expand.default, aten.permute.default)):
        return False
    av, bv = left.meta.get("val"), right.meta.get("val")
    if not all(isinstance(v, torch.Tensor) and v.ndim == 3 and v.dtype == torch.float32 for v in (av, bv)):
        return False
    out = node.meta.get("val")
    return (
        isinstance(out, torch.Tensor)
        and out.ndim == 3
        and out.dtype == torch.float32
        and statically_known_true(sym_eq(av.shape[0], bv.shape[0]))
        and statically_known_true(sym_eq(av.shape[2], bv.shape[1]))
        and statically_known_true(sym_eq(out.shape[0], av.shape[0]))
        and statically_known_true(sym_eq(out.shape[1], av.shape[1]))
        and statically_known_true(sym_eq(out.shape[2], bv.shape[2]))
    )


def _mask_kind(node: Node):
    if node.target != aten._to_copy.default or len(node.args) != 1 or node.kwargs != {"dtype": torch.float32}:
        return None
    base = node.args[0]
    dims: list[Any] = []
    views: list[Node] = []
    while isinstance(base, Node) and base.op == "call_function" and not base.kwargs:
        if base.target == aten.unsqueeze.default and len(base.args) == 2:
            dims.append(base.args[1])
        elif base.target == aten.slice.Tensor and len(base.args) >= 2:
            if len(base.args) > 2 and base.args[2] != 0:
                break
            if len(base.args) > 3 and base.args[3] != 9223372036854775807:
                break
            if len(base.args) > 4 and base.args[4] != 1:
                break
        else:
            break
        views.append(base)
        base = base.args[0]
    if not isinstance(base, Node) or base.op != "placeholder" or base.name != "attention_mask":
        return None
    x, y = base.meta.get("val"), node.meta.get("val")
    if not isinstance(x, torch.Tensor) or x.dtype != torch.int64 or x.ndim != 2 or not isinstance(y, torch.Tensor):
        return None
    dims_tuple = tuple(dims)
    if dims_tuple == (-1,) and y.ndim == 3:
        return "pooling_mask", base, views
    if dims_tuple in ((1, 1), (2, 1)) and y.ndim == 4:
        return "attention_mask", base, views
    return None


def _emit(graph, op, args, kwargs=None):
    kwargs = kwargs or {}
    result = graph.call_function(op, args, kwargs)
    values = tuple(a.meta["val"] if isinstance(a, Node) else a for a in args)
    result.meta["val"] = op(*values, **kwargs)
    return result


def adapt_masks(program) -> dict[str, list[str]]:
    """Move selected int64->FP32 casts before rank-expanding views."""
    graph = program.graph_module.graph
    hits = {"attention_mask": [], "pooling_mask": []}
    for node in list(graph.nodes):
        if node.op != "call_function":
            continue
        match = _mask_kind(node)
        if match is None:
            continue
        kind, base, views = match
        with graph.inserting_before(node):
            tail = _emit(graph, aten._to_copy.default, (base,), node.kwargs)
            for view in reversed(views):
                tail = _emit(graph, view.target, (tail, *view.args[1:]), view.kwargs)
        node.replace_all_uses_with(tail)
        graph.erase_node(node)
        hits[kind].append(node.name)
    if any(hits.values()):
        graph.eliminate_dead_code()
        graph.lint()
        program.graph_module.recompile()
        program.validate()
    return hits


def _materialize(tensor):
    if not isinstance(tensor, torch.Tensor) or tensor.device.type != "supa":
        return tensor
    fresh = torch.empty(tensor.shape, dtype=tensor.dtype, device=tensor.device)
    fresh.copy_(tensor)
    return fresh


@dataclass
class BmmMaterializationReport:
    selected_ordinals: tuple[int, ...]
    selected_nodes: tuple[str, ...]
    untouched_nodes: tuple[str, ...]


def bmm_report(program) -> BmmMaterializationReport:
    ordinal = -1
    selected: list[int] = []
    selected_names: list[str] = []
    untouched: list[str] = []
    for node in program.graph.nodes:
        if node.op != "call_function" or node.target != aten.bmm.default:
            continue
        ordinal += 1
        if _is_av_bmm(node):
            selected.append(ordinal)
            selected_names.append(node.name)
        else:
            untouched.append(node.name)
    return BmmMaterializationReport(tuple(selected), tuple(selected_names), tuple(untouched))


class _SelectedBmmMaterializeMode(torch.utils._python_dispatch.TorchDispatchMode):
    def __init__(self, selected_ordinals: tuple[int, ...]):
        super().__init__()
        self.selected = set(selected_ordinals)
        self.ordinal = -1
        self.hits: list[int] = []

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        kwargs = kwargs or {}
        if func == aten.bmm.default:
            self.ordinal += 1
            if self.ordinal in self.selected:
                self.hits.append(self.ordinal)
                args = (_materialize(args[0]), _materialize(args[1]), *args[2:])
        return func(*args, **kwargs)


@contextmanager
def materialize_attention_av(program) -> Iterator[BmmMaterializationReport]:
    """Materialize only graph-proven AV operands for direct or compiled calls."""
    report = bmm_report(program)
    mode = _SelectedBmmMaterializeMode(report.selected_ordinals)
    with mode:
        yield report
    if tuple(mode.hits) != report.selected_ordinals:
        raise RuntimeError(f"SUPA AV materialization hit mismatch: expected {report.selected_ordinals}, got {tuple(mode.hits)}")


def adapt_exported_program(program, *, enable_av=True, enable_masks=True):
    """Apply graph-safe mask changes and return an explicit hit report."""
    hits = {"attention_mask": [], "pooling_mask": [], "attention_av": [], "unchanged_bmm": []}
    if enable_masks:
        mask_hits = adapt_masks(program)
        hits.update(mask_hits)
    report = bmm_report(program)
    if enable_av:
        hits["attention_av"] = list(report.selected_nodes)
    hits["unchanged_bmm"] = list(report.untouched_nodes)
    return hits
