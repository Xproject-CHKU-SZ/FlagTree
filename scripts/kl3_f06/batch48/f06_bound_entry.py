"""Bind the executable only after graph selection. The custom op remains the meta ABI."""
import torch
from f06_edge_emit import write

def bind_pair(graph, bind, inputs, serial, eps, ir):
    op = torch.ops.f06_edge.pair.default
    ops = getattr(graph, "operations", ())
    begin = len(ops)
    pair = bind(op, inputs, serial, eps)
    if getattr(graph, "cpp_wrapper", True) or getattr(graph, "aot_mode", False):
        return pair
    nodes = [x for x in ops[begin:] if isinstance(x, ir.FallbackKernel)
             and getattr(x, "op_overload", None) is op]
    if len(nodes) == 1 and getattr(nodes[0], "python_kernel_name", None) == "torch.ops.f06_edge.pair.default":
        # A constant symbol in this node's Python wrapper. Keep the original
        # outputs, dependency list, alias metadata and all memory planning.
        nodes[0].python_kernel_name = "__import__('f06_bound_entry').issue"
    return pair

def issue(xs, serial, eps):
    # Dispatch modes, tensor subclasses and transformations must see the op.
    if (torch.is_grad_enabled() or torch.is_autocast_enabled("cuda")
        or torch._C._len_torch_dispatch_stack() or torch._C._are_functorch_transforms_active()
        or torch.overrides.has_torch_function(tuple(xs))
        or any(type(x) not in (torch.Tensor, torch.nn.Parameter) for x in xs)):
        return torch.ops.f06_edge.pair.default(xs, serial, eps)
    # extent checks out against every input before launching. The second
    # result is also independent, including on the reference fallback.
    out, side = write(*xs, serial=serial, eps=eps, out=torch.empty_like(xs[0]))
    base = side.untyped_storage().data_ptr()
    if out.untyped_storage().data_ptr() == base or any(t.untyped_storage().data_ptr() == base for t in xs):
        raise RuntimeError("Invalid secondary output alias")
    return out, side
