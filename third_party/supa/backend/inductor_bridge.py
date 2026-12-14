"""Register the SUPA device with PyTorch Inductor.

PyTorch treats cuda/xpu/mps as the only GPU backends. This module adds the
PrivateUse1 ``supa`` device to that registry so ``torch.compile`` can emit
Triton and hand it to the FlagTree SUPA backend. The C++ GPU wrapper is not
registered: it assumes a CUDA runtime.
"""

import threading
from contextlib import contextmanager

import torch

from .fp16 import active_fp16, widen

_REGISTERED = False
_LOCK = threading.Lock()


def _get_raw_supa_stream(device_idx):
    stream = torch.supa.current_stream(device_idx)
    for attr in ("supa_stream", "stream", "cuda_stream"):
        if hasattr(stream, attr):
            value = getattr(stream, attr)
            if hasattr(value, "value"):
                value = value.value
            return int(value)
    return int(stream)


def get_raw_stream(device_idx):
    return _get_raw_supa_stream(device_idx)


@contextmanager
def supa_device_guard(device_idx):
    old = torch.supa.current_device()
    torch.supa.set_device(device_idx)
    try:
        yield
    finally:
        torch.supa.set_device(old)


def _register_codegen():
    from torch._inductor import utils as inductor_utils
    from torch._inductor.codegen.common import register_backend_for_device
    from torch._inductor.codegen.triton import TritonScheduling
    from torch._inductor.codegen.wrapper import PythonWrapperCodegen

    if "supa" not in inductor_utils.GPU_TYPES:
        inductor_utils.GPU_TYPES.append("supa")
    inductor_utils.get_gpu_type.cache_clear()
    inductor_utils.GPU_KERNEL_BIN_EXTS["supa"] = ".birelf"
    register_backend_for_device(
        "supa",
        TritonScheduling,
        PythonWrapperCodegen,
    )


def _register_interface():
    from torch._dynamo.device_interface import (
        DeviceInterface,
        register_interface_for_device,
    )

    class SupaInterface(DeviceInterface):
        class Event(torch.supa.Event):
            pass

        class Stream(torch.supa.Stream):
            pass

        @staticmethod
        def current_device():
            return torch.supa.current_device()

        @staticmethod
        def set_device(device):
            return torch.supa.set_device(device)

        @staticmethod
        def device_count():
            if hasattr(torch.supa, "device_count"):
                return torch.supa.device_count()
            return 1

        @staticmethod
        def is_available():
            return torch.supa.is_available()

        @staticmethod
        def synchronize(device=None):
            if device is None:
                return torch.supa.synchronize()
            try:
                return torch.supa.synchronize(device)
            except TypeError:
                return torch.supa.synchronize()

        @staticmethod
        def get_raw_stream(device_idx):
            return _get_raw_supa_stream(device_idx)

        @staticmethod
        def get_compute_capability(device=None):
            del device
            return 100

        @staticmethod
        def is_bf16_supported(including_emulation=False):
            del including_emulation
            return True

        @staticmethod
        def is_triton_capable(device=None):
            del device
            return True

        @staticmethod
        def memory_allocated(device=None):
            if hasattr(torch.supa, "memory_allocated"):
                return torch.supa.memory_allocated(device)
            return 0

        @staticmethod
        def exchange_device(device):
            old = torch.supa.current_device()
            torch.supa.set_device(device)
            return old

        @staticmethod
        def maybe_exchange_device(device):
            old = torch.supa.current_device()
            if device is not None and device >= 0:
                torch.supa.set_device(device)
            return old

        class Worker:
            @staticmethod
            def current_device():
                return torch.supa.current_device()

            @staticmethod
            def set_device(device):
                torch.supa.set_device(device)

            @staticmethod
            def get_device_properties(device=None):
                if device is None:
                    device = torch.supa.current_device()
                if isinstance(device, torch.device):
                    device = device.index
                return torch.supa.get_device_properties(device)

    register_interface_for_device("supa", SupaInterface)
    for i in range(SupaInterface.device_count()):
        register_interface_for_device(f"supa:{i}", SupaInterface)


def _register_op_overrides():
    from torch._inductor.codegen.common import (
        DeviceOpOverrides,
        register_device_op_overrides,
    )

    class SupaDeviceOpOverrides(DeviceOpOverrides):
        def import_get_raw_stream_as(self, name):
            return (
                "from triton.backends.supa.inductor_bridge "
                f"import get_raw_stream as {name}, supa_device_guard"
            )

        def set_device(self, device_idx):
            return f"torch.supa.set_device({device_idx})"

        def synchronize(self):
            return "torch.supa.synchronize()"

        def device_guard(self, device_idx):
            # Extern-only graphs (linear/mm) never import the Triton stream
            # helper, so the guard has to be something the wrapper already has.
            return f"torch.supa.device({device_idx})"

    register_device_op_overrides("supa", SupaDeviceOpOverrides())


def _register_has_triton():
    import sys

    import torch.utils._triton as triton_utils

    original = triton_utils.has_triton

    def has_triton():
        try:
            if torch.supa.is_available():
                return True
        except Exception:
            pass
        return original()

    triton_utils.has_triton = has_triton
    # Inductor modules bind has_triton at import time.
    for mod in list(sys.modules.values()):
        if mod is not None and getattr(mod, "has_triton", None) is original:
            mod.has_triton = has_triton


def _materialize_for_sudnn(tensor):
    """Allocate a tensor whose torch_br physical shape matches ``tensor``.

    Inductor ``reinterpret_tensor`` updates PyTorch sizes and strides but
    leaves the Biren physical shape behind. SUDNN ``bmm`` then rejects the
    batch dimension (``matrix_b batch dim cannot meet broadcast condition``)
    even when ``is_contiguous()`` is already true, so ``require_contiguous``
    does not insert a copy. A fresh ``empty`` gets a physical shape SUDNN
    accepts; ``copy_`` moves the logical values across. A transpose has to
    be rebuilt first: ``copy_`` rejects a split on any dim other than 0.
    """
    tensor = _realize_supa(tensor)
    fresh = torch.empty(tensor.shape, dtype=tensor.dtype, device=tensor.device)
    fresh.copy_(tensor)
    return fresh


def _realize_rows(tensor):
    """Gather dim 0 into a contiguous tensor.

    Each row must already be contiguous (``stride(-1) == 1``). ``index_select``
    accepts an odd leading dimension; a direct gather of a column-strided
    transpose does not, because that copy is checked as a 2-die global shape.
    """
    index = torch.arange(tensor.shape[0], device="cpu").to(device=tensor.device)
    return torch.index_select(tensor, 0, index)


def _realize_dim01_transpose(tensor):
    """Contiguous copy of ``parent.transpose(0, 1)`` when ``parent`` is contiguous.

    ``index_select`` along the packed rows keeps every gathered shape even.
    A direct ``contiguous()`` of this view is a dim-1 split and is rejected.
    """
    parent = tensor.transpose(0, 1)
    flat = parent.reshape(-1, parent.shape[-1])
    outer = tensor.shape[0]
    inner = parent.shape[0]
    columns = torch.arange(inner)
    rows = torch.arange(outer)
    index = (columns.view(1, -1) * outer + rows.view(-1, 1)).reshape(-1)
    index = index.to(device=tensor.device)
    return torch.index_select(flat, 0, index).reshape(tensor.shape)


def _realize_supa(tensor):
    """Make a SUPA view contiguous without a dim-1 memory copy.

    ``copy_`` of a transpose is rejected (``split other than dim=0``).
    A pointwise op also rejects an odd dimension on a 2-die part.
    """
    if tensor is None or tensor.is_contiguous():
        return tensor
    if tensor.dim() >= 2 and tensor.stride(-1) == 1:
        if tensor.dim() == 2:
            return _realize_rows(tensor)
        flipped = tensor.transpose(0, 1)
        if flipped.is_contiguous():
            return _realize_dim01_transpose(tensor)
        return torch.stack([_realize_supa(tensor[i]) for i in range(tensor.shape[0])], 0)
    if tensor.dim() == 2 and tensor.stride(0) == 1:
        # Even shapes can be realized by a pointwise kernel. That kernel reads
        # the logical transpose; index_select's copy rejects this mem arch.
        if all(size % 2 == 0 for size in tensor.shape):
            return tensor * 1
        parent = tensor.transpose(0, 1)
        if not parent.is_contiguous():
            parent = _realize_rows(parent)
        return _realize_rows(parent.transpose(0, 1))
    if tensor.dim() > 2:
        return torch.stack([_realize_supa(tensor[i]) for i in range(tensor.shape[0])], 0)
    if tensor.is_floating_point():
        return tensor * 1
    return tensor + 0


def _repack_supa(tensor):
    """Copy a SUPA tensor into storage whose indexing matches PyTorch strides.

    A Biren matmul result can report a normal stride while a slice reads a
    different element than ``tensor.cpu()``. Attention then multiplies the
    wrong key rows. A fresh ``empty`` plus ``copy_`` follows the logical order.
    """
    if tensor is None or getattr(getattr(tensor, "device", None), "type", None) != "supa":
        return tensor
    fresh = torch.empty(tensor.shape, dtype=tensor.dtype, device=tensor.device)
    fresh.copy_(tensor)
    return fresh


def _register_supa_sdpa():
    """Run SUPA attention in query chunks.

    The fused SDPA kernel builds a workspace that does not fit for a
    SigLIP image (about 729 tokens, 16 heads). Scores are computed with
    matmul and softmax over a short query block instead.
    """
    import torch.nn.functional as F

    current = F.scaled_dot_product_attention
    if getattr(current, "_supa_chunked", False):
        return

    def scaled_dot_product_attention(
        query, key, value, attn_mask=None, dropout_p=0.0, is_causal=False, scale=None, **kwargs
    ):
        if getattr(query, "device", None) is None or query.device.type != "supa" or dropout_p:
            return current(
                query, key, value, attn_mask=attn_mask, dropout_p=dropout_p,
                is_causal=is_causal, scale=scale, **kwargs
            )
        # The fused kernel either allocates a workspace that does not fit
        # (SigLIP, 729 tokens) or falls back to a math implementation that
        # calls repeat_interleave, which this part does not implement. Grouped
        # query attention, used by Qwen3, hits that fallback and the embeddings
        # no longer match a CPU run. Scores are computed per head instead.
        mode = active_fp16(query)
        if mode is not None and key.dtype == query.dtype and value.dtype == query.dtype:
            mode.calls["supa.scaled_dot_product_attention"] += 1
            # Widen before the BR166M two-die transpose and compute scores in FP32.
            return scaled_dot_product_attention(
                widen(query), widen(key), widen(value), widen(attn_mask),
                dropout_p, is_causal, scale=scale, **kwargs,
            ).half()
        query, key, value = _repack_supa(query), _repack_supa(key), _repack_supa(value)
        if attn_mask is not None:
            attn_mask = _repack_supa(attn_mask)
        batch, heads, seq, dim = query.shape
        kv_heads = key.shape[1]
        key_len = key.shape[-2]
        scale_value = dim ** -0.5 if scale is None else scale
        batch_out = []
        for bidx in range(batch):
            head_out = []
            for hidx in range(heads):
                kv_idx = hidx * kv_heads // heads
                query_h = query[bidx, hidx]
                if not query_h.is_contiguous():
                    query_h = _realize_supa(query_h)
                key_t = _realize_supa(key[bidx, kv_idx].transpose(0, 1))
                value_h = value[bidx, kv_idx]
                if not value_h.is_contiguous():
                    value_h = _realize_supa(value_h)
                pieces = []
                for start in range(0, seq, 64):
                    block = query_h[start:start + 64]
                    scores = _matmul_even(block, key_t) * scale_value
                    if is_causal:
                        rows = torch.arange(start, start + block.shape[0], device=query.device)
                        cols = torch.arange(key_len, device=query.device)
                        scores = scores.masked_fill(
                            cols.view(1, -1) > rows.view(-1, 1),
                            torch.finfo(scores.dtype).min,
                        )
                    if attn_mask is not None:
                        mask = attn_mask
                        if mask.dim() >= 3 and mask.shape[0] == batch:
                            mask = mask[bidx]
                        elif mask.dim() >= 3 and mask.shape[0] == 1:
                            mask = mask[0]
                        if mask.dim() >= 3 and mask.shape[0] == heads:
                            mask = mask[hidx]
                        elif mask.dim() >= 3 and mask.shape[0] == 1:
                            mask = mask[0]
                        if mask.dim() >= 2 and mask.shape[-2] == seq:
                            mask = mask[..., start:start + block.shape[0], :]
                        if mask.dtype == torch.bool:
                            # True marks positions that take part in attention.
                            scores = scores.masked_fill(~mask, torch.finfo(scores.dtype).min)
                        else:
                            scores = scores + mask
                    probs = torch.softmax(scores.float(), dim=-1).to(dtype=value.dtype)
                    pieces.append(_matmul_even(probs, value_h))
                head_out.append(torch.cat(pieces, dim=0))
            batch_out.append(torch.stack(head_out, dim=0))
        return torch.stack(batch_out, dim=0)

    scaled_dot_product_attention._supa_chunked = True
    F.scaled_dot_product_attention = scaled_dot_product_attention


_RAW_MATMUL = torch.matmul


def _matmul_even(left, right):
    """2D matmul that bypasses the SUPA matmul hook.

    The hook rewrites rank-3+ batches. These attention products are already
    2D, including odd sequence lengths, which ``F.pad`` itself rejects.
    """
    if not left.is_contiguous():
        left = _realize_supa(left)
    if not right.is_contiguous():
        right = _realize_supa(right)
    # bf16 matmul rejects an odd sequence on a 2-die part. fp32 accepts it.
    out_dtype = left.dtype
    if out_dtype != torch.float32 or right.dtype != torch.float32:
        left = left.float()
        right = right.float()
    out = _RAW_MATMUL(left, right)
    if out_dtype != torch.float32:
        out = out.to(out_dtype)
    return out


def _register_supa_matmul():
    """Materialize a transposed SUPA operand before matmul.

    ``image_embeds.t()`` is a view split on dim 1. sudnn then tries to copy
    it across memory architectures and rejects any split other than dim 0.
    A fresh tensor has the logical shape as its physical layout.
    """
    current = torch.matmul
    if getattr(current, "_supa_materialized", False):
        return

    def matmul(*args, **kwargs):
        if len(args) >= 2 and getattr(args[0], "device", None) is not None and args[0].device.type == "supa":
            def prepare(tensor):
                tensor = _realize_supa(tensor)
                # A contiguous rank-3+ tensor can still carry the old Biren
                # physical shape. bmm rejects that as a batch mismatch.
                if tensor.dim() > 2:
                    tensor = _materialize_for_sudnn(tensor)
                return tensor

            left, right = prepare(args[0]), prepare(args[1])
            args = (left, right) + args[2:]
        return current(*args, **kwargs)

    matmul._supa_materialized = True
    torch.matmul = matmul


def _register_supa_linear():
    """Realize a transposed SUPA activation before ``F.linear``.

    ``nn.MultiheadAttention(batch_first=True)`` transposes to sequence-first.
    The fused linear kernel then copies that view and rejects the dim-1 split.
    """
    import torch.nn.functional as F

    current = F.linear
    if getattr(current, "_supa_materialized", False):
        return

    def linear(input, weight, bias=None):
        mode = active_fp16(input)
        if mode is not None and weight.dtype == input.dtype and (bias is None or bias.dtype == input.dtype):
            mode.calls["supa.linear"] += 1
            return linear(widen(input), mode.linear_operand(weight), mode.linear_operand(bias)).half()
        if getattr(input, "device", None) is not None and input.device.type == "supa":
            if not input.is_contiguous():
                input = _realize_supa(input)
            if not weight.is_contiguous():
                weight = _realize_supa(weight)
        return current(input, weight, bias)

    linear._supa_materialized = True
    F.linear = linear


def _register_supa_single_query_mha():
    """Keep single-query attention in device FP32 until the output projection."""
    import torch.nn.functional as F
    from functools import wraps
    from inspect import signature

    current = F.multi_head_attention_forward
    if getattr(current, "_supa_single_query", False):
        return

    parameters = signature(current)

    @wraps(current)
    def forward(query, key, value, *args, **kwargs):
        mode = active_fp16(query)
        if (mode is None or query.ndim != 3 or query.shape[0] != 1
                or active_fp16(key) is not mode or active_fp16(value) is not mode):
            return current(query, key, value, *args, **kwargs)

        # In MHA, key/value identity determines whether to pack the projection.
        # Keep that identity when converting operands, including optional masks.
        converted = {}
        def compute(arg):
            if active_fp16(arg) is not mode:
                return arg
            if id(arg) not in converted:
                converted[id(arg)] = mode.linear_operand(arg)
            return converted[id(arg)]

        mode.calls["supa.single_query_multi_head_attention"] += 1
        bound = parameters.bind(query, key, value, *args, **kwargs)
        operands = {name: compute(arg) for name, arg in bound.arguments.items()}
        packed = operands.get("in_proj_weight")
        if packed is not None and not operands.get("use_separate_proj_weight", False):
            # The packed KV path transposes a five-dimensional tensor. This
            # backend supports the equivalent three matrix projections.
            if packed.sbp().is_sb:
                packed = packed.to_sbp("BB", 0)
            width = query.shape[-1]
            for index, name in enumerate(("q_proj_weight", "k_proj_weight", "v_proj_weight")):
                rows = torch.arange(index * width, (index + 1) * width, device=packed.device)
                operands[name] = torch.index_select(packed, 0, rows)
            operands.update(in_proj_weight=None, use_separate_proj_weight=True)
        out, weights = current(**operands)
        out = out.squeeze(0).half().unsqueeze(0)
        if weights is not None:
            weights = weights.squeeze(-2).half().unsqueeze(-2)
        return out, weights

    forward._supa_single_query = True
    F.multi_head_attention_forward = forward


def _register_supa_torch_bmm():
    """Eager ``bmm`` sees the same physical-layout mismatch as Inductor.

    ``MultiheadAttention`` calls ``torch.bmm`` on a per-head transpose.
    That view is rebuilt, then copied into a fresh tensor SUDNN accepts.
    """
    current = torch.bmm
    if getattr(current, "_supa_materialized", False):
        return

    def bmm(input, mat2, *, out=None):
        mode = active_fp16(input)
        if mode is not None and mat2.dtype == input.dtype and out is None:
            mode.calls["supa.bmm"] += 1
            return bmm(widen(input), widen(mat2)).half()
        if getattr(input, "device", None) is not None and input.device.type == "supa":
            input = _materialize_for_sudnn(input)
            mat2 = _materialize_for_sudnn(mat2)
        if out is None:
            return current(input, mat2)
        return current(input, mat2, out=out)

    bmm._supa_materialized = True
    torch.bmm = bmm


def _register_supa_bmm_materialize():
    """Copy SUPA ``bmm`` inputs and outputs into fresh tensors before SUDNN."""
    from torch._inductor.select_algorithm import extern_kernels

    current = extern_kernels.bmm
    if getattr(current, "_supa_materialized", False):
        return

    def bmm(mat1, mat2, *, out=None):
        if mat1.device.type != "supa":
            return current(mat1, mat2, out=out)
        mat1_f = _materialize_for_sudnn(mat1)
        mat2_f = _materialize_for_sudnn(mat2)
        if out is None:
            return current(mat1_f, mat2_f)
        out_f = torch.empty(out.shape, dtype=out.dtype, device=out.device)
        current(mat1_f, mat2_f, out=out_f)
        out.copy_(out_f)
        return out

    bmm._supa_materialized = True
    extern_kernels.bmm = bmm


def _register_supa_constant_fold():
    """Read Inductor's uniform folded scalars from host memory.

    Inference constant folding replaces a uniform tensor with
    ``aten.full(shape, tensor.item())``. On SUPA the first ``item()`` of a
    bool tensor returns False while a CPU copy of the same storage is True.
    The causal-mask identity is ``full([16], True)`` viewed to ``[16, 1]``.
    Folding that view with the bad scalar rewrites it to ``full([16, 1],
    False)``, and the compiled mask is entirely the dtype minimum.
    """
    from torch._inductor.fx_passes import joint_graph
    from torch.multiprocessing.reductions import StorageWeakRef

    folder = joint_graph.UniformValueConstantFolder
    current = folder.add_node_replacement
    if getattr(current, "_supa_host_scalar", False):
        return

    def add_node_replacement(self, node, tensor):
        value_tensor = tensor
        if tensor.device.type == "supa":
            value_tensor = tensor.detach().cpu()
        self.node_replacements[node] = value_tensor.flatten()[0].item()
        self.node_replacements_shapes[node] = node.meta["val"].shape
        self.constant_data_ptrs[node] = StorageWeakRef(tensor.untyped_storage())

    add_node_replacement._supa_host_scalar = True
    folder.add_node_replacement = add_node_replacement


def _eager_qwen_rope():
    """Keep Qwen3 RoPE eager under ``torch.compile``.

    A single Inductor kernel that stores both ``cos`` and ``sin`` as bf16
    returns ``cos(0) == 0.0078125``. Compiling either output alone matches
    eager bitwise, and ``torch.autocast(enabled=False)`` is not required to
    reproduce the failure. Outer SUPA autocast is off
    (``torch.is_autocast_enabled("supa")`` is False; the PrivateUse1 default
    dtype is still fp16 while ``get_amp_supported_dtype()`` is bf16), so
    leaving this forward eager does not drop the explicit ``.float()`` math.
    """
    try:
        from transformers.models.qwen3.modeling_qwen3 import Qwen3RotaryEmbedding
    except Exception:
        return
    current = Qwen3RotaryEmbedding.forward
    if getattr(current, "_supa_eager_rope", False):
        return
    disabled = torch.compiler.disable(current)
    disabled._supa_eager_rope = True
    Qwen3RotaryEmbedding.forward = disabled


def _shrink_supa_configs(configs):
    """Halve a reduction tile that cannot be resident.

    SUPA's register file is 32768. ``suFuncAttrMaxThreadsPerBlock``
    falls once a kernel uses more than 64 registers, and a 16-warp
    block (512 threads) is then rejected at launch. A smaller
    ``R*_BLOCK`` keeps the same math and uses fewer registers per
    thread. Warps are reduced only after the tile is already small.
    """
    import copy

    shrunk = []
    seen = set()
    for cfg in configs:
        new = copy.deepcopy(cfg)
        rkeys = [
            key
            for key in new.kwargs
            if key.startswith("R") and "BLOCK" in key
        ]
        changed = False
        if rkeys:
            key = max(rkeys, key=lambda name: new.kwargs[name])
            if new.kwargs[key] > 64:
                new.kwargs[key] //= 2
                changed = True
        if not changed and new.num_warps > 1:
            new.num_warps //= 2
            changed = True
        if not changed:
            continue
        ident = (
            new.num_warps,
            new.num_stages,
            tuple(sorted(new.kwargs.items())),
        )
        if ident in seen:
            continue
        seen.add(ident)
        shrunk.append(new)
    return shrunk


def _register_supa_launch_fit():
    """Recompile a SUPA kernel whose block does not fit on one SPC."""
    from torch._inductor.runtime.triton_heuristics import CachingAutotuner

    current = CachingAutotuner.precompile
    if getattr(current, "_supa_launch_fit", False):
        return

    def precompile(self, *args, **kwargs):
        last_error = None
        for _attempt in range(5):
            try:
                return current(self, *args, **kwargs)
            except RuntimeError as exc:
                last_error = exc
                if "No valid triton configs" not in str(exc):
                    raise
                if getattr(getattr(self, "device_props", None), "type", None) != "supa":
                    raise
                if self.compile_results:
                    sources = [result.config for result in self.compile_results]
                else:
                    sources = list(self.configs or [])
                shrunk = _shrink_supa_configs(sources)
                if not shrunk:
                    raise
                self.compile_results = []
                self.launchers = []
                self.configs = shrunk
        raise last_error

    precompile._supa_launch_fit = True
    CachingAutotuner.precompile = precompile


def _pair(value):
    # Conv2d passes padding="valid" through to F.conv2d. That is zero padding.
    if value == "valid":
        return (0, 0)
    if isinstance(value, str):
        return None
    if isinstance(value, (tuple, list)):
        first, second = _pair(value[0]), _pair(value[1])
        if first is None or second is None:
            return None
        return (first[0], second[0])
    return (int(value), int(value))


def _conv2d_patch_linear(input, weight, bias, stride, padding, dilation, groups):
    """Lower a non-overlapping patch conv to a GEMM.

    sudnn Conv2dFwd only accepts stride (1, 1) or (2, 2). ViT patch
    embeddings use stride equal to the kernel (14 or 32) and valid
    padding, which is a crop to a multiple of the patch plus one linear
    layer. The crop matches conv2d's floor division, so a 384 input with
    a 14 patch keeps 378 pixels.
    """
    stride = _pair(stride)
    padding = _pair(padding)
    dilation = _pair(dilation)
    if stride is None or padding is None or dilation is None:
        return None
    if groups != 1 or dilation != (1, 1) or padding != (0, 0):
        return None
    if input.ndim != 4 or weight.ndim != 4:
        return None
    n, channels, height, width = input.shape
    out_channels, weight_channels, kernel_h, kernel_w = weight.shape
    if weight_channels != channels or stride != (kernel_h, kernel_w):
        return None
    if height < kernel_h or width < kernel_w:
        return None
    out_h = (height - kernel_h) // kernel_h + 1
    out_w = (width - kernel_w) // kernel_w + 1
    used_h = out_h * kernel_h
    used_w = out_w * kernel_w
    cropped = input[:, :, :used_h, :used_w]
    patches = cropped.reshape(n, channels, out_h, kernel_h, out_w, kernel_w)
    patches = patches.permute(0, 2, 4, 1, 3, 5).reshape(
        n, out_h * out_w, channels * kernel_h * kernel_w
    )
    flat_weight = weight.reshape(out_channels, -1)
    out = torch.nn.functional.linear(patches, flat_weight, bias)
    return out.reshape(n, out_h, out_w, out_channels).permute(0, 3, 1, 2).contiguous()


def _install_hf_model_compat():
    """Fill APIs that cached remote models still call.

    jina-embeddings-v2 imports ``transformers.onnx.OnnxConfig``, which this
    transformers build no longer ships. jina-embeddings-v3's LoRA wrapper
    never calls ``post_init``, so ``all_tied_weights_keys`` is missing when
    weights move off the meta device. nomic-embed-text-v1.5 still calls
    ``get_extended_attention_mask``, removed from ``PreTrainedModel``.
    """
    import sys
    import types

    import torch
    from torch import nn

    if "transformers.onnx" not in sys.modules:
        try:
            import transformers.onnx  # noqa: F401
        except ModuleNotFoundError:
            onnx_mod = types.ModuleType("transformers.onnx")

            class OnnxConfig:
                def __init__(self, config=None, task="default"):
                    self.config = config
                    self.task = task

            onnx_mod.OnnxConfig = OnnxConfig
            sys.modules["transformers.onnx"] = onnx_mod

    import transformers.pytorch_utils as pytorch_utils

    if not hasattr(pytorch_utils, "find_pruneable_heads_and_indices"):

        def find_pruneable_heads_and_indices(heads, n_heads, head_size, already_pruned_heads):
            mask = torch.ones(n_heads, head_size)
            heads = set(heads) - set(already_pruned_heads)
            for head in heads:
                head = head - sum(1 if pruned < head else 0 for pruned in already_pruned_heads)
                mask[head] = 0
            mask = mask.view(-1).contiguous().eq(1)
            index = torch.arange(len(mask))[mask].long()
            return heads, index

        pytorch_utils.find_pruneable_heads_and_indices = find_pruneable_heads_and_indices

    from transformers.configuration_utils import PretrainedConfig

    config_get = PretrainedConfig.__getattribute__
    if not getattr(config_get, "_supa_defaults", False):
        config_defaults = {
            "is_decoder": False,
            "add_cross_attention": False,
        }

        def _config_getattribute(self, key):
            try:
                return config_get(self, key)
            except AttributeError:
                if key in config_defaults:
                    return config_defaults[key]
                raise

        _config_getattribute._supa_defaults = True
        PretrainedConfig.__getattribute__ = _config_getattribute

    from transformers.modeling_utils import PreTrainedModel

    mover = getattr(PreTrainedModel, "_move_missing_keys_from_meta_to_device", None)
    if mover is not None and not getattr(mover, "_supa_tied_keys", False):

        def _move_missing_keys(self, *args, **kwargs):
            if not hasattr(self, "all_tied_weights_keys"):
                try:
                    self.all_tied_weights_keys = self.get_expanded_tied_weights_keys(
                        all_submodels=False
                    )
                except Exception:
                    tied = getattr(self, "_tied_weights_keys", None) or {}
                    self.all_tied_weights_keys = dict(tied)
            return mover(self, *args, **kwargs)

        _move_missing_keys._supa_tied_keys = True
        PreTrainedModel._move_missing_keys_from_meta_to_device = _move_missing_keys

    if getattr(nn.Module, "get_extended_attention_mask", None) is None:

        def get_extended_attention_mask(
            self, attention_mask, input_shape, device=None, dtype=None
        ):
            try:
                param = next(self.parameters())
            except StopIteration:
                param = None
            if dtype is None:
                dtype = param.dtype if param is not None else torch.float32
                if not dtype.is_floating_point:
                    dtype = torch.float32
            if device is None:
                if attention_mask is not None:
                    device = attention_mask.device
                elif param is not None:
                    device = param.device
            if attention_mask is None:
                attention_mask = torch.ones(input_shape, device=device)
            if attention_mask.dim() == 2:
                extended = attention_mask[:, None, None, :]
            elif attention_mask.dim() == 3:
                extended = attention_mask[:, None, :, :]
            else:
                extended = attention_mask
            extended = extended.to(dtype=dtype)
            return (1.0 - extended) * torch.finfo(dtype).min

        nn.Module.get_extended_attention_mask = get_extended_attention_mask

        def get_head_mask(self, head_mask, num_hidden_layers, is_attention_chunked=False):
            if head_mask is None:
                return [None] * num_hidden_layers
            if head_mask.dim() == 1:
                head_mask = head_mask.unsqueeze(0).unsqueeze(0).unsqueeze(-1).unsqueeze(-1)
                head_mask = head_mask.expand(num_hidden_layers, -1, -1, -1, -1)
            elif head_mask.dim() == 2:
                head_mask = head_mask.unsqueeze(1).unsqueeze(-1).unsqueeze(-1)
            if is_attention_chunked:
                head_mask = head_mask.unsqueeze(-1)
            return head_mask

        def invert_attention_mask(self, encoder_attention_mask):
            if encoder_attention_mask.dim() == 3:
                extended = encoder_attention_mask[:, None, :, :]
            elif encoder_attention_mask.dim() == 2:
                extended = encoder_attention_mask[:, None, None, :]
            else:
                extended = encoder_attention_mask
            dtype = extended.dtype if extended.dtype.is_floating_point else torch.float32
            try:
                dtype = next(self.parameters()).dtype
            except StopIteration:
                pass
            extended = extended.to(dtype=dtype)
            return (1.0 - extended) * torch.finfo(dtype).min

        nn.Module.get_head_mask = get_head_mask
        nn.Module.invert_attention_mask = invert_attention_mask


def _register_supa_einsum():
    """Replace the two Jina attention einsums sudnn cannot reorder.

    ``bthd,bshd->bhts`` and ``bhts,bshd->bthd`` are QK and PV. sudnn
    rejects the einsum layout with ``[reorder] can not match``. The same
    products are batched matmuls after swapping the head axis.
    """
    current = torch.einsum
    if getattr(current, "_supa_mha", False):
        return

    def einsum(equation, *operands):
        normalized = equation.replace(" ", "")
        device = getattr(operands[0], "device", None) if operands else None
        if device is not None and device.type == "supa":
            if normalized == "bthd,bshd->bhts":
                query, key = operands
                return torch.matmul(
                    query.transpose(1, 2),
                    key.transpose(1, 2).transpose(-1, -2),
                )
            if normalized == "bhts,bshd->bthd":
                scores, value = operands
                return torch.matmul(scores, value.transpose(1, 2)).transpose(1, 2).contiguous()
        return current(equation, *operands)

    einsum._supa_mha = True
    torch.einsum = einsum


def _register_supa_conv2d():
    """Route unsupported SUPA conv2d strides through the patch GEMM."""
    import torch.nn.functional as F

    current = F.conv2d
    if getattr(current, "_supa_patch_linear", False):
        return

    def conv2d(input, weight, bias=None, stride=1, padding=0, dilation=1, groups=1):
        if getattr(input, "device", None) is None or input.device.type != "supa":
            return current(input, weight, bias, stride, padding, dilation, groups)
        if _pair(stride) in ((1, 1), (2, 2)):
            return current(input, weight, bias, stride, padding, dilation, groups)
        rewritten = _conv2d_patch_linear(
            input, weight, bias, stride, padding, dilation, groups
        )
        if rewritten is not None:
            return rewritten
        return current(input, weight, bias, stride, padding, dilation, groups)

    conv2d._supa_patch_linear = True
    F.conv2d = conv2d


def register_supa_inductor():
    """Register SUPA once per process. Safe to call from every compile test."""
    global _REGISTERED
    with _LOCK:
        if _REGISTERED:
            return
        _register_codegen()
        _register_interface()
        _register_op_overrides()
        _register_has_triton()
        _register_supa_bmm_materialize()
        _register_supa_matmul()
        _register_supa_linear()
        _register_supa_single_query_mha()
        _register_supa_torch_bmm()
        _register_supa_sdpa()
        _register_supa_constant_fold()
        _register_supa_launch_fit()
        _register_supa_conv2d()
        _register_supa_einsum()
        _install_hf_model_compat()
        _eager_qwen_rope()
        # Inductor's async worker pickles the compile job. The SUPA compiler
        # keeps a process-wide BirenLLC lock, which cannot cross that boundary.
        from torch._inductor import config as inductor_config

        inductor_config.compile_threads = 1
        _REGISTERED = True
