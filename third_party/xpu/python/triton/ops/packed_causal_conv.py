"""Packed depthwise causal convolution with the channel vector kept on one axis."""
import torch
import triton
import triton.language as tl


@triton.jit
def packed_channel_causal_conv(x, weight, bias, residual, starts, output, channels: tl.constexpr,
                              xs: tl.constexpr, xc: tl.constexpr, ws: tl.constexpr, wt: tl.constexpr,
                              rs: tl.constexpr, rc: tl.constexpr, width: tl.constexpr,
                              HAS_BIAS: tl.constexpr, HAS_RESIDUAL: tl.constexpr, SILU: tl.constexpr,
                              BLOCK: tl.constexpr):
    token = tl.program_id(1)
    first = tl.load(starts + token)
    c = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    acc = tl.full((BLOCK,), 0, tl.float32)
    for tap in tl.static_range(width):
        t = token + tap + 1 - width
        values = tl.load(x + t.to(tl.int64) * xs + c * xc,
                         (t >= first) & (c < channels), other=0).to(tl.float32)
        weights = tl.load(weight + c * ws + tap * wt, c < channels, other=0).to(tl.float32)
        acc += values * weights
    if HAS_BIAS:
        acc += tl.load(bias + c, c < channels, other=0).to(tl.float32)
    if SILU:
        acc = acc * tl.sigmoid(acc)
    if HAS_RESIDUAL:
        acc += tl.load(residual + token.to(tl.int64)*rs + c*rc,c<channels,other=0).to(tl.float32)
    tl.store(output + token.to(tl.int64) * channels + c, acc, c < channels)

def packed_causal_conv1d(x, weight, cu_seqlens, *, bias=None, residual=None, activation=None):
    """Evaluate an inference-only packed depthwise causal convolution on P800.

    x has shape [1, tokens, channels], weight has shape [channels, taps], and
    cu_seqlens contains segment boundaries including zero and the final token
    count. Each segment starts with an empty history.
    """
    if x.ndim != 3 or x.size(0) != 1 or weight.ndim != 2 or weight.size(0) != x.size(2):
        raise ValueError("Expected packed input [1, T, C] and weight [C, W]")
    if weight.size(1) == 0 or activation not in (None, "silu", "swish"):
        raise ValueError("Expected a nonempty filter and optional SiLU activation")
    if cu_seqlens.ndim != 1 or cu_seqlens.numel() < 2 or cu_seqlens.dtype not in (torch.int32, torch.int64):
        raise ValueError("Expected a one-dimensional integer segment boundary tensor")
    if bias is not None and bias.shape != (x.size(2),):
        raise ValueError("Expected one bias per channel")
    if residual is not None and residual.shape != x.shape:
        raise ValueError("Residual must have the packed input shape")
    operands = [t for t in (x, weight, bias, residual) if t is not None]
    if any(t.device != x.device or t.dtype != x.dtype for t in operands) or cu_seqlens.device != x.device:
        raise ValueError("Convolution operands must share an input dtype and device, including device-local boundaries")
    if x.dtype not in (torch.float16, torch.float32):
        raise ValueError("Expected FP16 or FP32 convolution operands")
    if torch.is_grad_enabled() and any(t.requires_grad for t in operands):
        raise NotImplementedError("Packed convolution supports inference")
    if cu_seqlens[0].item() != 0 or cu_seqlens[-1].item() != x.size(1) or (cu_seqlens[1:] < cu_seqlens[:-1]).any().item():
        raise ValueError("Segment boundaries must monotonically cover the packed input")
    output = torch.empty(x.shape, dtype=x.dtype, device=x.device)
    if x.numel():
        ids = torch.arange(x.size(1), dtype=cu_seqlens.dtype, device=x.device)
        segments = torch.searchsorted(cu_seqlens[1:].contiguous(), ids, right=True)
        starts = cu_seqlens.index_select(0, segments)
        _launch_packed_channels(x, weight, bias, residual, starts, output, activation)
    return output


def _launch_packed_channels(x, weight, bias, residual, starts, output, activation):
    channels = x.size(2)
    residual_arg = x if residual is None else residual
    return packed_channel_causal_conv[(triton.cdiv(channels, 256), x.size(1), 1)](
        x, weight, weight if bias is None else bias.contiguous(), residual_arg, starts, output,
        channels, x.stride(1), x.stride(2), weight.stride(0), weight.stride(1),
        residual_arg.stride(1), residual_arg.stride(2), weight.size(1), bias is not None,
        residual is not None, activation is not None, 256)
