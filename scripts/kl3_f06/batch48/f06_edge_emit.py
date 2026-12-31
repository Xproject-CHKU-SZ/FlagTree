"""Bind a selected typed expression once, at its unique sink."""

import torch
from torch._inductor import ir
from torch._inductor.lowering import view
from torch._inductor.select_algorithm import ExternKernelChoice
from torch._inductor.virtualized import ops


def write(*xs, serial, eps, out):
    from f06_edge_kernel import execute
    from live_extent import active
    return execute(active.get(), serial, eps, xs, out)


@torch.library.custom_op("f06_edge::pair", mutates_args=())
def pair(xs: list[torch.Tensor], serial: str, eps: float) -> tuple[torch.Tensor, torch.Tensor]:
    return write(*xs, serial=serial, eps=eps, out=torch.empty_like(xs[0]))


@pair.register_fake
def fake_pair(xs, serial, eps):
    return torch.empty_like(xs[0]), torch.empty_like(xs[0])


_choice = ExternKernelChoice(write, name="f06_expression_v1")


def materialize(graph, draft, current, args, group, delayed, counts):
    from f06_full_emit import bind
    code = draft.edges.code[group]
    program = code.program
    # Hold only boundary IR handles. A node that disappears cannot be used by
    # the remaining graph, except the explicit second result of a row program.
    boundary = delayed.setdefault(group, {})
    v = draft.values[current]
    if v.op == "projection":
        boundary["matrix"] = args
    elif v.op != "norm":
        for k, val in zip(draft.edges.ops[current][1:], args):
            if type(k) is int and k in code.leaves:
                boundary[k] = val
    ref = draft.results[draft.order[current]]
    dtype = ref.get_dtype()
    shape = list(ref.get_size())
    if current != group[-1]:
        return ir.Pointwise.create(device=ref.get_device(), dtype=dtype, ranges=shape,
                                   inner_fn=lambda idx: ops.constant(0., dtype))
    delayed.pop(group)
    operands = [boundary[i] for i in code.leaves]
    serial = draft.edges.serial[group]
    eps = 0.
    result_shape = shape
    if program.root == "dot":
        x, w, b = boundary["matrix"]
        result_shape = [-1, shape[-1]]
        operands = [view(x, [-1, x.get_size()[-1]]), w, b] + [view(t, result_shape) for t in operands]
    elif program.root == "row":
        operands.extend(args[2:4])
        eps = args[4]
    inputs = [ir.ExternKernel.require_contiguous(a) for a in operands]
    counts["expr_" + program.root] += 1
    if program.dual:
        from f06_bound_entry import bind_pair
        out, side = bind_pair(graph, bind, inputs, serial, eps, ir)
        graph.env[draft.order[code.writeback]] = side
        return out
    if program.root == "dot":
        result_shape = [inputs[0].get_size()[0], shape[-1]]
    layout = ir.FixedLayout(ref.get_device(), dtype, result_shape,
                            ir.FlexibleLayout.contiguous_strides(result_shape))
    y = _choice.bind(inputs, layout, serial=serial, eps=eps).output_node()
    return view(y, shape) if program.root == "dot" else y

