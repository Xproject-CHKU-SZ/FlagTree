"""BR166M inference dispatch for operators that require FP32 device operands."""
from collections import Counter
from contextvars import ContextVar

import torch
from torch.utils._python_dispatch import TorchDispatchMode
from torch.utils.weak import WeakIdKeyDictionary

_active = ContextVar("supa_fp16_forward", default=None)


def active_fp16(tensor):
    if isinstance(tensor, torch.Tensor) and tensor.device.type == "supa" and tensor.dtype == torch.float16:
        return _active.get()
    return None


def widen(tensor):
    """Cast a dense transpose through its packed view before SUPA reorders it."""
    if not isinstance(tensor, torch.Tensor) or tensor.dtype != torch.float16:
        return tensor
    mode = active_fp16(tensor)
    view = mode.views.get(tensor) if mode is not None else None
    if view is not None:
        op, base, args, kwargs = view
        value = widen(base)
        if op in (torch.ops.aten.select.int, torch.ops.aten.slice.Tensor):
            value = _replicate_split_rows(value)
        return op(value, *args, **kwargs)
    if not tensor.is_contiguous():
        order = sorted(range(tensor.ndim), key=lambda d: -tensor.stride(d))
        packed = tensor.permute(order)
        if packed.is_contiguous():
            inverse = [order.index(i) for i in range(tensor.ndim)]
            return packed.float().permute(inverse)
    if tensor.ndim == 3 and tensor.shape[1] == 1:
        # MHA exposes a physical matrix as a batch of single-token sequences.
        return tensor.squeeze(1).float().unsqueeze(1)
    return tensor.float()


def _replicate_split_rows(tensor):
    sbp = tensor.sbp()
    if sbp.is_sb and sbp.first_axis == 0:
        return tensor.to_sbp("BB", 0)
    return tensor


def _stack_unbound_rows(rows):
    # Each row is an alias into a two-die allocation. Select from the full
    # matrix so torch_br sees its original split and its real row offsets.
    groups = {}
    for position, (parent, index) in enumerate(rows):
        group = groups.setdefault(id(parent), (parent, [], []))
        group[1].append(index)
        group[2].append(position)
    chunks, positions = [], []
    for parent, indices, order in groups.values():
        index = torch.tensor(indices, device=parent.device, dtype=torch.int64)
        chunks.append(torch.index_select(widen(_replicate_split_rows(parent)), 0, index))
        positions.extend(order)
    result = chunks[0] if len(chunks) == 1 else torch.cat(chunks, dim=0)
    if len(chunks) > 1:
        inverse = sorted(range(len(positions)), key=positions.__getitem__)
        result = torch.index_select(result, 0, torch.tensor(inverse, device=result.device))
    return result.half()


class SupaFP16Forward(TorchDispatchMode):
    """Widen a bounded set of inference operations and retain their public dtype."""

    def __init__(self, flag_gems=False, excluded_ops=(), fp32_activations=False):
        super().__init__()
        aten = torch.ops.aten
        excluded = set(excluded_ops)
        rsub = {aten.rsub.Scalar: "rsub_scalar", aten.rsub.Tensor: "rsub_tensor"}
        self.gems_rsub = {op for op, name in rsub.items()
                          if flag_gems and not {"rsub", name, str(op).removeprefix("aten.")} & excluded}
        self.calls = Counter()
        self.linear_operands = WeakIdKeyDictionary()
        self.unbound_rows = WeakIdKeyDictionary()
        self.views = WeakIdKeyDictionary()
        self.view_ops = {aten.slice.Tensor, aten.transpose.int, aten.permute.default,
                         aten.expand.default, aten.select.int}

        self.sequence_ops = {aten.stack.default, aten.cat.default}
        self.inplace = {aten.add_.Tensor, aten.add_.Scalar}
        self.reductions = {aten.sum.dim_IntList, aten.sum.default, aten.mean.dim, aten.mean.default, aten.linalg_vector_norm.default}
        self.widen = self.reductions | self.inplace | self.sequence_ops | {
            aten.embedding.default, aten.gather.default, aten.index_select.default, aten.index.Tensor, aten.clamp.default, aten.sigmoid.default,
            aten.pow.Tensor_Scalar, aten.exp.default, aten.sqrt.default, aten.mul.Tensor, aten.mul.Scalar,
            aten.add.Tensor, aten.add.Scalar, aten.div.Tensor, aten.div.Scalar,
            aten.linear.default, aten.mm.default, aten.bmm.default,
            aten.addmm.default, aten.matmul.default,
            aten.layer_norm.default, aten.native_layer_norm.default,
            torch.ops.supa.supa_layer_norm_eval.default,
            aten.softmax.int, aten._softmax.default,
        }
        self.widen.update(set(rsub) - self.gems_rsub)
        activations = {aten.gelu.default: "gelu", aten.silu.default: "silu", aten.relu.default: "relu",
                       aten.tanh.default: "tanh", aten.clamp_min.default: "clamp_min"}
        self.widen.update(op for op, name in activations.items() if fp32_activations or not flag_gems or name in excluded)

    def prepare_linear_parameters(self, model):
        """Retain device compute buffers for this immutable FP16 inference model.

        On BR166M, recycling a temporary FP32 projection operand between
        successive linear calls can produce the previous projection's values.
        Prepare the operands before activating the first layer, and keep their
        allocations alive until inference finishes. The model owns FP16 weights.
        """
        self.linear_operands.clear()
        for layer in model.modules():
            if isinstance(layer, torch.nn.Linear):
                for param in (layer.weight, layer.bias):
                    if (param is not None and param.device.type == "supa" and param.dtype == torch.float16
                            and param not in self.linear_operands):
                        self.linear_operands[param] = param.float()

    def linear_operand(self, value):
        if value is not None:
            cached = self.linear_operands.get(value)
            if cached is not None:
                return cached
        return widen(value)

    def __enter__(self):
        super().__enter__()
        self.token = _active.set(self)
        return self

    def __exit__(self, *exc):
        self.linear_operands.clear()
        _active.reset(self.token)
        return super().__exit__(*exc)

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        kwargs = kwargs or {}
        aten = torch.ops.aten
        if (func in self.gems_rsub
                and active_fp16(args[0]) is not None
                and (func is aten.rsub.Scalar or active_fp16(args[1]) is not None)):
            from flag_gems.ops.rsub import rsub_scalar, rsub_tensor

            kernel = rsub_scalar if func is aten.rsub.Scalar else rsub_tensor
            return kernel(*args, **kwargs)
        if func in self.view_ops and active_fp16(args[0]) is not None:
            output = func(*args, **kwargs)
            if output is not args[0] and (not output.is_contiguous() or output.storage_offset() != 0):
                self.views[output] = (func, args[0], args[1:], kwargs)
            return output
        if func is aten.unbind.int and active_fp16(args[0]) is not None and args[0].ndim == 2:
            views = func(*args, **kwargs)
            if (args[1] if len(args) > 1 else 0) in (0, -2):
                for index, view in enumerate(views):
                    self.unbound_rows[view] = (args[0], index)
            return views
        if func is aten.stack.default and args[0] and args[0][0].ndim == 1 and (args[1] if len(args) > 1 else 0) in (0, -2):
            rows = [self.unbound_rows.get(view) for view in args[0]]
            if all(row is not None for row in rows):
                self.calls["supa.stack_unbound_rows"] += 1
                return _stack_unbound_rows(rows)
        if args and func in (aten._to_copy.default, aten.to.device, aten.to.dtype_layout, aten.cpu.default):
            if func is aten.to.device:
                target, dtype = args[1:3]
            elif func is aten.cpu.default:
                target, dtype = torch.device("cpu"), torch.float16
            else:
                target, dtype = kwargs.get("device"), kwargs.get("dtype") or torch.float16
            if target is not None and torch.device(target).type == "cpu" and active_fp16(args[0]) is not None:
                placement = args[0].sbp()
                if placement.is_sb and placement.first_axis != 0:
                    # A device pointwise op materializes a host-readable layout.
                    # Adding negative zero also preserves the sign of an input zero.
                    self.calls["supa.fp16_to_host_via_fp32"] += 1
                    contiguous = widen(args[0]) + (-0.0)
                    if func is aten.to.device:
                        host = func(contiguous, target, torch.float32, *args[3:], **kwargs)
                    elif func is aten.cpu.default:
                        host = func(contiguous, **kwargs)
                    else:
                        host = func(contiguous, **{**kwargs, "dtype": torch.float32})
                    return host.to(dtype)
        if func not in self.widen:
            return func(*args, **kwargs)
        source = args[0] if func in self.sequence_ops else args
        floats = [v for v in source if isinstance(v, torch.Tensor) and v.is_floating_point()]
        if not floats or any(v.device.type != "supa" or v.dtype != torch.float16 for v in floats):
            return func(*args, **kwargs)
        self.calls[str(func)] += 1
        if func in self.sequence_ops:
            inputs = ([widen(v) for v in args[0]], *args[1:])
        else:
            if func in (aten.index.Tensor, aten.index_select.default, aten.gather.default, aten.embedding.default):
                args = (_replicate_split_rows(args[0]), *args[1:])
            inputs = tuple(widen(v) for v in args)
        if func in (aten.softmax.int, aten._softmax.default):
            value, dim = inputs[:2]
            flat = value.ndim == 3 and value.shape[1] == 1 and dim in (-1, 2)
            if flat:
                value, dim = value.squeeze(1), -1
            if func is aten._softmax.default:
                dtype = torch.float32 if args[2] else torch.float16
                result = func(value, dim, False)
            else:
                dtype = args[2] if len(args) > 2 else kwargs.get("dtype")
                dtype = dtype or torch.float16
                result = func(value, dim, torch.float32 if dtype == torch.float16 else dtype)
            result = result.to(dtype)
            return result.unsqueeze(1) if flat else result
        if func in self.reductions:
            dtype = kwargs.get("dtype")
            options = {**kwargs, "dtype": torch.float32 if dtype in (None, torch.float16) else dtype}
            return func(*inputs, **options).to(dtype or torch.float16)
        if (func is torch.ops.supa.supa_layer_norm_eval.default
                and inputs[0].ndim == 3 and inputs[0].shape[1] == 1
                and len(inputs[1]) == 1):
            # A one-token MHA result is physically a matrix on BR166M. Keep
            # the reduction in that rank so the fused kernel sees its layout.
            x = inputs[0]
            return func(x.squeeze(1), *inputs[1:], **kwargs).half().unsqueeze(1)
        result = func(*inputs, **kwargs)
        if func in self.inplace:
            return args[0].copy_(result.half())
        if isinstance(result, tuple):
            return tuple(value.half() for value in result)
        return result.half()
