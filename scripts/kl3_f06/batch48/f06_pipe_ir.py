"""Infer producer/row-reduction regions on actual Inductor TensorBox edges.

Only the semantic markers belong to this module. Neither the eager interpreter
nor uninstrumented compilations get new rules for the standard ATen operators.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
import math
import os
from unittest.mock import patch

import torch
from torch._inductor import ir
from torch._inductor.lowering import fallback_handler, register_lowering
from torch._inductor.virtualized import V

active = ContextVar("f06_pipe_decisions", default=None)
aten = torch.ops.aten
MAP = {aten.add.Tensor: 0, aten.sub.Tensor: 1, aten.mul.Tensor: 2}


def enabled():
    mode = os.getenv("F06_IR_PIPELINE", "0")
    if mode not in ("0", "1"):
        raise ValueError("Unknown IR region mode")
    if mode == "1":
        from f06_total_plan import enabled as total
        if not total():
            raise ValueError("Pipeline requires paired total-task routing")
    return mode == "1"


def resources(width):
    # 2 input pairs, live residuals, 2 affine vectors, reduction and output
    # temporaries, all conservatively charged as FP32 at padded width.
    if type(width) is not int or width < 64 or width % 64 or width > 1024:
        return None
    block = 1 << (width - 1).bit_length()
    live = 14 * 4 * block * 4
    if live > 256 * 1024:
        return None
    return dict(block=block, stages=2, tile_rows=4, vector_bytes=live)


@torch.library.custom_op('f06_deferred::normalize', mutates_args=())
def _norm(x: torch.Tensor, shape: list[int], w: torch.Tensor | None,
          bias: torch.Tensor | None, eps: float) -> torch.Tensor:
    return torch.nn.functional.layer_norm(x, shape, w, bias, eps)


@_norm.register_fake
def _fake_norm(x, shape, w, bias, eps):
    return x.new_empty(x.shape)


@torch.library.custom_op('f06_deferred::project', mutates_args=())
def _project(x: torch.Tensor, w: torch.Tensor, b: torch.Tensor, exact: bool) -> torch.Tensor:
    y = torch.nn.functional.linear(x, w, b)
    return torch.nn.functional.gelu(y, approximate='none') if exact else y


@_project.register_fake
def _fake_project(x, w, b, exact):
    return x.new_empty((*x.shape[:-1], w.shape[0]))


@torch.library.custom_op('f06_deferred::map_norm', mutates_args=())
def _single(a: torch.Tensor, b: torch.Tensor, w: torch.Tensor, s: torch.Tensor,
            eps: float, op: int) -> torch.Tensor:
    from f06_pipe_rows import execute
    return execute(a, b, w, s, eps, op, False)


@_single.register_fake
def _fake_single(a, b, w, s, eps, op):
    return a.new_empty(a.shape)


@torch.library.custom_op('f06_deferred::map_norm_pair', mutates_args=())
def _pair(a: torch.Tensor, b: torch.Tensor, w: torch.Tensor, s: torch.Tensor,
          eps: float, op: int) -> tuple[torch.Tensor, torch.Tensor]:
    from f06_pipe_rows import execute
    return execute(a, b, w, s, eps, op, True)


@_pair.register_fake
def _fake_pair(a, b, w, s, eps, op):
    return a.new_empty(a.shape), a.new_empty(a.shape)


norm_marker = torch.ops.f06_deferred.normalize.default
project_marker = torch.ops.f06_deferred.project.default


@dataclass
class Decision:
    report: dict
    rates: object
    alternative: bool
    producers: dict
    allow_cpu: bool


@register_lowering(project_marker, type_promotion_kind=None)
def project(x, w, b, exact):
    # The guarded out= / SDK / FlagTree implementation is only bound at IR
    # lowering. Its concrete tile or descriptor remains open until calibration.
    from row_fusion import lower_linear
    state = active.get()
    if state is None:
        raise ValueError("Missing projection scope")
    kind = "linear_gelu" if exact else "linear"
    state.report[kind] += 1
    return lower_linear(x, w, b, exact)


def same_tensor(t, x, dims):
    return (isinstance(t, ir.TensorBox) and t.get_device() == x.get_device()
            and t.get_dtype() == x.get_dtype() and tuple(t.get_size()) == tuple(dims))


def region(state, x, n, w, s, eps):
    def decline(reason):
        log = state.report['ineligible']
        log[reason] = log.get(reason, 0) + 1

    graph = V.graph
    dest = graph.current_node
    source = dest.args[0]
    found = state.producers.get((id(graph), source))
    if not found or graph.env.get(source) is not x or found[0] is not x:
        return decline('producer')
    _, a, b, op = found
    if not resources(n) or not math.isfinite(eps) or eps <= 0:
        return decline('resource')
    if x.get_device().type != ('cpu' if state.allow_cpu else 'cuda'):
        return decline('device')
    sizes = tuple(x.get_size())
    if (x.get_dtype() not in (torch.float32, torch.float16) or len(sizes) < 2 or sizes[-1] != n
            or not all(same_tensor(t, x, sizes) for t in (a, b))
            or not all(same_tensor(t, x, (n,)) for t in (w, s))):
        return decline('layout')
    # The graph must be read-only. Repoint only unexecuted residual users,
    # never an existing alias or an input buffer. An earlier use cannot be
    # undone by substituting an IR value in the interpreter environment.
    from f06_ir_lowering import readonly
    if not readonly(dest.graph) or dest not in source.users:
        return decline('mutable')
    users = set(source.users) - {dest}
    node = source.next
    while node is not dest:
        if node in users or node.op == 'output':
            return decline('prior_user')
        node = node.next
    if users and not source.meta['val'].is_contiguous():
        return decline('non_dense')
    sizevars = graph.sizevars
    hint = getattr(sizevars, 'optimization_hint', None) or sizevars.size_hint
    rows = int(hint(math.prod(sizes[:-1]), fallback=0))
    if not 0 < rows*n < 2**31 - 192*n:
        return decline('extent')
    bs = 2 if x.get_dtype() == torch.float16 else 4
    eliminated = (1 if users else 2)*rows*n*bs
    rates = state.rates
    gain = rates.launch_us + eliminated/rates.bytes_per_us
    # Charge inactive lanes and any partly occupied pair of tiles.
    pad = (resources(n)['block'] - n)*rows
    gain -= max(9*pad/rates.ops_per_us, ((-rows) % 8)*n*bs*2/rates.bytes_per_us)
    decision = dict(producer=source.name, consumer=dest.name, width=n, rows_hint=rows,
                    operation=op, extra_users=len(users), eliminated_bytes=eliminated,
                    gain_us=gain, **resources(n), applied=False)
    state.report['choices'].append(decision)
    if gain <= rates.min_gain_us:
        return None
    state.report['proposed'] += 1
    if not state.alternative:
        return None
    # Independent buffers are owned by Inductor. Never write into inputs.
    operands = [ir.ExternKernel.require_contiguous(t) for t in (a, b, w, s)]
    impl = torch.ops.f06_deferred.map_norm_pair if users else torch.ops.f06_deferred.map_norm
    bind = fallback_handler(impl.default, add_to_fallback_set=False)
    out = bind(*operands, float(eps), op)
    if users:
        out, side = out
        graph.env[source] = side
    state.report['applied'] += 1
    decision['applied'] = True
    return out


@register_lowering(norm_marker, type_promotion_kind=None)
def normalize(x, shape, w, s, eps):
    state = active.get()
    if state is None or len(shape) != 1:
        raise ValueError('Missing normalization scope')
    n = int(shape[0])
    out = region(state, x, n, w, s, eps)
    if out is not None:
        return out
    state.report['external_norm'] += 1
    bind = fallback_handler(aten.layer_norm.default, add_to_fallback_set=False)
    return bind(x, shape, w, s, eps, torch.backends.cudnn.enabled)


@contextmanager
def planning(report, rates, alternate, *, cpu_test=False):
    from torch._inductor.graph import GraphLowering

    decisions = dict(linear=0, linear_gelu=0, external_norm=0, maps=0,
                     proposed=0, applied=0, ineligible={}, choices=[], alternate=alternate)
    report['pipeline'] = decisions
    state = Decision(decisions, rates, alternate, {}, cpu_test)
    token = active.set(state)
    original = GraphLowering.call_function

    def call(graph, target, args, kwargs):
        result = original(graph, target, args, kwargs)
        if (active.get() is state and target in MAP and len(args) == 2
                and set(kwargs) <= {'alpha'} and kwargs.get('alpha', 1) == 1
                and all(isinstance(t, ir.TensorBox) for t in (*args, result))
                and isinstance(result.data, ir.StorageBox)
                and isinstance(result.data.data, ir.Pointwise)):
            state.producers[id(graph), graph.current_node] = (result, *args, MAP[target])
            decisions['maps'] += 1
        return result

    try:
        with patch.object(GraphLowering, 'call_function', call):
            yield
    finally:
        active.reset(token)

