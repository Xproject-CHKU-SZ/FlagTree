"""Compile repeated activation gates, preserving surrounding ATen device operations."""
import copy
import itertools
import operator
import time
import types

import torch
from torch import nn
from torch.fx import GraphModule, Node
from torch.nn import functional as F


def _gate(x, y, approximate):
    return F.gelu(x, approximate=approximate) * y


_gate_ids = itertools.count()


def _backend_gate():
    # Dynamo attaches guards (including the backend) to the code object.
    # Keep one per region, shared by all its layers and dynamic lengths.
    code = _gate.__code__.replace(co_name=f"_gate_f06_{next(_gate_ids)}")
    return types.FunctionType(code, _gate.__globals__, _gate.__name__)


def _pair(n):
    if n.op != "call_function" or n.target not in (operator.mul, torch.mul, torch.ops.aten.mul.Tensor):
        return
    if len(n.args) != 2 or n.kwargs:
        return
    a, y = n.args
    if not isinstance(a, Node) or not isinstance(y, Node):
        return
    if a.op != "call_function" or a.target not in (F.gelu, torch.ops.aten.gelu.default):
        return
    if len(a.users) != 1 or len(a.args) != 1 or set(a.kwargs) - {"approximate"}:
        return
    x = a.args[0]
    mode = a.kwargs.get("approximate", "none")
    if not isinstance(x, Node) or mode not in ("tanh", "none"):
        return
    # The up projection may be evaluated between GELU and its product.
    # No other intermediate operation may modify the GELU input.
    cur = a.next
    while cur is not n:
        linear = cur.target in (F.linear, torch.ops.aten.linear.default, torch.ops.aten.linear)
        if cur.op != "call_function" or ("out" in cur.kwargs or not linear and
                str(cur.target) not in ("_dynamo_workaround.linear", "_dynamo_workaround.linear.default")):
            return
        cur = cur.next
    return x, y, mode, a


class GatedRegion(nn.Module):
    def __init__(self, lower, info):
        super().__init__()
        def backend(gm, inputs):
            started = time.perf_counter()
            fn = lower(gm, inputs)
            info["build_s"].append(time.perf_counter() - started)
            return fn
        self.op = torch.compile(_backend_gate(), backend=backend, fullgraph=True, dynamic=True)

    def forward(self, x, y, approximate):
        return self.op(x, y, approximate)


def _strided(pair):
    x, y, _, _ = pair
    a = x.meta.get("example_value")
    b = y.meta.get("example_value")
    return (isinstance(a, torch.Tensor) and isinstance(b, torch.Tensor)
            and a.layout == b.layout == torch.strided and a.ndim == b.ndim and a.ndim >= 2
            and a.is_contiguous() and not b.is_contiguous() and b.stride(-1) == 1)


def lower_regions(gm, examples, lower, audit, *, with_rms=False, strided_only=False):
    """One guarded executable per layout, shared by all matching layers."""
    module = GraphModule(gm, copy.deepcopy(gm.graph))
    graph = module.graph
    pairs = [(n, p) for n in graph.nodes if (p := _pair(n)) is not None]
    if strided_only:
        pairs = [(n, p) for n, p in pairs if _strided(p)]
    if len(pairs) < 2:
        # This candidate would otherwise recompile the entire unchanged graph.
        # Let the search evaluate its unmodified native route once.
        raise ValueError("no repeated activation gates for the selected layout")
    stats = dict(backend="F06 selective", route="inductor_gated_regions", gates=len(pairs),
                 remainder="original captured ATen", build_s=[])
    if with_rms:
        from weighted_rms import fuse_weighted
        stats.update(route="inductor_weighted_gates", weighted=fuse_weighted(graph))
        if not stats["weighted"]:
            raise ValueError("no eligible weighted FP32 RMS regions")
    if strided_only:
        stats.update(route="inductor_strided_weighted_gates" if with_rms else "inductor_strided_gates",
                     gate_layout="strided multiplier, contiguous final dimension")
    audit.append(stats)
    name = "_kl3_gate"
    while hasattr(module, name):
        name += "_"
    module.add_module(name, GatedRegion(lower, stats))
    for node, (x, y, mode, act) in pairs:
        node.op = "call_module"
        node.target = name
        node.args = (x, y, mode)
        graph.erase_node(act)
    graph.lint()
    module.recompile()
    return module.forward
