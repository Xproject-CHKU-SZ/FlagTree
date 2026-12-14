"""Executable tensor-algebra fission rules for input-specialized inference graphs.

emit takes an ATen overload and its ordinary arguments. A graph builder can
record the call and return its tensor result, or a test can execute it directly.
Returning NotImplemented leaves the caller's original operator in place.
"""
import math

import torch


aten = torch.ops.aten
FAMILIES = ('softmax', 'layer_norm', 'gelu', 'split')
_FLOAT = (torch.float16, torch.bfloat16, torch.float32, torch.float64)


def _broadcast(emit, value, shape):
    if tuple(value.shape) == tuple(shape):
        return value
    return emit(aten.expand.default, value, list(shape))


def _cast(emit, value, dtype):
    return value if value.dtype == dtype else emit(aten.to.dtype, value, dtype)


def _contiguous(emit, value):
    return value if value.is_contiguous() else emit(aten.contiguous.default, value)


def _softmax(emit, op, values):
    x, dim, option = values
    if op in (aten._softmax.default, aten._log_softmax.default):
        if option and (x.dtype != torch.float16 or x.device.type == 'cpu'):
            return NotImplemented
        dtype = torch.float32 if option else x.dtype
    else:
        dtype = option if option is not None else x.dtype
    if dtype not in _FLOAT or not x.ndim or not -x.ndim <= dim < x.ndim or not x.numel():
        return NotImplemented
    axes = [dim % x.ndim]
    y = _cast(emit, x, dtype)
    if dtype in (torch.float16, torch.bfloat16):
        y = _cast(emit, y, torch.float32)
    largest = emit(aten.amax.default, y, axes, True)
    shift = emit(aten.sub.Tensor, y, _broadcast(emit, largest, y.shape))
    exp = emit(aten.exp.default, shift)
    total = emit(aten.sum.dim_IntList, exp, axes, True)
    if op in (aten.log_softmax.int, aten._log_softmax.default):
        log_total = emit(aten.log.default, total)
        result = emit(aten.sub.Tensor, shift, _broadcast(emit, log_total, y.shape))
    else:
        result = emit(aten.div.Tensor, exp, _broadcast(emit, total, y.shape))
    return _contiguous(emit, _cast(emit, result, dtype))


def _layer_norm(emit, op, values):
    x, shape, weight, bias, eps = values[:5]
    if (x.dtype not in (torch.float32, torch.float64) or not shape or len(shape) > x.ndim
            or tuple(x.shape[-len(shape):]) != tuple(shape) or not x.numel()):
        return NotImplemented
    for param in (weight, bias):
        if param is not None and (tuple(param.shape) != tuple(shape) or param.dtype != x.dtype
                                  or param.layout != torch.strided or param.device != x.device):
            return NotImplemented
    axes = list(range(x.ndim-len(shape), x.ndim))
    # Keep the two moments in a single reduction. E[x^2] - E[x]^2 loses
    # precision for large offsets and near-constant inputs.
    variance, mean = emit(aten.var_mean.correction, x, axes, correction=0, keepdim=True)
    centered = emit(aten.sub.Tensor, x, _broadcast(emit, mean, x.shape))
    invstd = emit(aten.rsqrt.default, emit(aten.add.Scalar, variance, eps))
    result = emit(aten.mul.Tensor, centered, _broadcast(emit, invstd, x.shape))
    if weight is not None:
        result = emit(aten.mul.Tensor, result, _broadcast(emit, weight, x.shape))
    if bias is not None:
        result = emit(aten.add.Tensor, result, _broadcast(emit, bias, x.shape))
    result = _contiguous(emit, result)
    if op == aten.native_layer_norm.default:
        return result, _contiguous(emit, mean), _contiguous(emit, invstd)
    return result


def _gelu(emit, op, values):
    x, approximation = values
    if x.dtype not in _FLOAT or approximation not in ('none', 'tanh'):
        return NotImplemented
    y = _cast(emit, x, torch.float32) if x.dtype in (torch.float16, torch.bfloat16) else x
    if approximation == 'none':
        curve = emit(aten.erf.default, emit(aten.mul.Scalar, y, math.sqrt(0.5)))
    else:
        cube = emit(aten.mul.Tensor, emit(aten.mul.Tensor, y, y), y)
        inner = emit(aten.add.Tensor, y, emit(aten.mul.Scalar, cube, 0.044715))
        curve = emit(aten.tanh.default, emit(aten.mul.Scalar, inner, math.sqrt(2 / math.pi)))
    result = emit(aten.mul.Tensor, emit(aten.mul.Scalar, y, 0.5), emit(aten.add.Scalar, curve, 1.0))
    return _cast(emit, result, x.dtype)


def _split(emit, op, values):
    x, parts, dim = values
    if not x.ndim or not -x.ndim <= dim < x.ndim:
        return NotImplemented
    size = x.shape[dim]
    if op in (aten.chunk.default, aten.split.Tensor):
        if parts <= 0 or not size:
            return NotImplemented
        step = (size + parts - 1) // parts if op == aten.chunk.default else parts
        lengths = [min(step, size-start) for start in range(0, size, step)]
    else:
        lengths = parts
        if not lengths or any(n < 0 for n in lengths) or sum(lengths) != size:
            return NotImplemented
    start = 0
    outputs = []
    for length in lengths:
        outputs.append(emit(aten.slice.Tensor, x, dim, start, start+length))
        start += length
    return outputs


_RULES = {
    aten.softmax.int: ('softmax', _softmax), aten._softmax.default: ('softmax', _softmax),
    aten.log_softmax.int: ('softmax', _softmax), aten._log_softmax.default: ('softmax', _softmax),
    aten.layer_norm.default: ('layer_norm', _layer_norm),
    aten.native_layer_norm.default: ('layer_norm', _layer_norm),
    aten.gelu.default: ('gelu', _gelu),
    aten.chunk.default: ('split', _split), aten.split.Tensor: ('split', _split),
    aten.split_with_sizes.default: ('split', _split),
}


def decompose(op, args, kwargs, emit, families=FAMILIES):
    """Expand one ATen inference call, preserving public outputs and split views."""
    if not isinstance(op, torch._ops.OpOverload):
        return NotImplemented
    entry = _RULES.get(op)
    if entry is None or entry[0] not in families:
        return NotImplemented
    values = [args[i] if i < len(args) else kwargs.get(param.name, param.default_value)
              for i, param in enumerate(op._schema.arguments)]
    x = values[0]
    if x.layout != torch.strided or x.is_quantized or x.is_nested:
        return NotImplemented
    return entry[1](emit, op, values)


def p800_row_call(op, args, kwargs):
    """A contracted implementation of a complete, single-output FP32 row operation."""
    if op not in (aten.softmax.int, aten._softmax.default, aten.layer_norm.default):
        return None
    values = [args[i] if i < len(args) else kwargs.get(param.name, param.default_value)
              for i, param in enumerate(op._schema.arguments)]
    x = values[0]
    if (x.device.type != 'cuda' or x.layout != torch.strided or x.dtype != torch.float32
            or x.is_nested or not x.ndim or any(type(n) is not int or n <= 0 for n in x.shape)):
        return None
    from triton.experimental.graph_fusion._p800_inductor_gelu import _on_p800
    if not _on_p800(x.device):
        return None
    if op == aten.layer_norm.default:
        from triton.experimental.graph_fusion import _p800_model_layernorm  # register lowering
        _, shape, weight, bias, eps, _ = values
        return torch.ops.flagtree_p800.vendor_layernorm.default, (x, list(shape), weight, bias, eps)
    _, dim, option = values
    if (x.ndim < 2 or x.shape[-1] < 2 or dim not in (-1, x.ndim - 1)
            or (op == aten._softmax.default and option is not False)
            or (op == aten.softmax.int and option not in (None, torch.float32))):
        return None
    from triton.experimental.graph_fusion._p800_model_schedule import short_softmax_revision
    return torch.ops.flagtree_p800.model_short_softmax.default, (x, dim, short_softmax_revision())


def contract_row_region(graph, ops, operands, target, arguments):
    """Replace a contiguous, private FX expansion; preserve every escaped intermediate."""
    if not ops:
        return None
    first, last = ops[0], ops[-1]
    members = set(ops)
    if any(node in members for node in operands):
        return None
    for node, following in zip(ops, ops[1:]):
        if node.next is not following or any(user not in members for user in node.users):
            return None
    with graph.inserting_before(first):
        result = graph.call_function(target, arguments)
    result.meta = dict(last.meta)
    last.replace_all_uses_with(result)
    for node in reversed(ops):
        graph.erase_node(node)
    return result


def primitive_fission(families=FAMILIES):
    """Return an inference dispatch mode for concrete shapes.

    For a schedulable FX graph, enter this mode *inside* the callable traced
    by make_fx. The enclosing tracer then records each emitted ATen primitive.
    """
    from torch.utils._python_dispatch import TorchDispatchMode

    if isinstance(families, str):
        families = (families,)
    selected = frozenset(families)
    if not selected.issubset(FAMILIES):
        raise ValueError(f'Unknown fission families: {sorted(selected.difference(FAMILIES))}')

    def execute(primitive, *args, **kwargs):
        return primitive(*args, **kwargs)

    class PrimitiveMode(TorchDispatchMode):
        def __torch_dispatch__(self, op, types, args=(), kwargs=None):
            kwargs = kwargs or {}
            if op in _RULES and not torch.is_grad_enabled():
                x = args[0] if args else kwargs['self' if 'self' in kwargs else 'input']
                if all(type(dim) is int for dim in x.shape):
                    result = decompose(op, args, kwargs, execute, selected)
                    if result is not NotImplemented:
                        return result
            return op(*args, **kwargs)

    return PrimitiveMode()
