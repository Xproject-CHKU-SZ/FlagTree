"""Preserve the P800 vendor reduction order for reviewed encoder projections."""
import functools
import types

import torch
import torch.nn.functional as F

from ._operator_precision import _linear, _lower_reviewed, _value
from ._source_precision import from_transformer_module


_SIGLIP_LAYER = 'transformers.models.siglip.modeling_siglip.SiglipEncoderLayer'
_SIGLIP2_LAYER = 'transformers.models.siglip2.modeling_siglip2.Siglip2EncoderLayer'
_MODERN_ATTN = 'transformers.models.modernbert.modeling_modernbert.ModernBertAttention'


@functools.lru_cache(maxsize=1)
def _pooled_attention():
    # M01: reuse Torch's attention implementation and its packed/split projection
    # helpers. Give only these functions a private Linear with an AOT fake ABI.
    namespace = dict(F.multi_head_attention_forward.__globals__, linear=_linear)
    for fn in (F._in_projection, F._in_projection_packed, F.multi_head_attention_forward):
        clone = types.FunctionType(fn.__code__, namespace, fn.__name__, fn.__defaults__, fn.__closure__)
        clone.__kwdefaults__ = fn.__kwdefaults__
        namespace[fn.__name__] = clone
    return namespace[F.multi_head_attention_forward.__name__]


def _pool_forward(*args, **kwargs):
    return _pooled_attention()(*args, **kwargs)


def _siglip_pool(node):
    if node.target is not F.multi_head_attention_forward or len(node.args) < 5:
        return False
    q, k, v, width, heads = node.args[:5]
    return (k is v and q is not k and (width, heads) == (768, 12)
            and from_transformer_module(node, 'transformers.models.siglip.modeling_siglip.SiglipMultiheadAttentionPoolingHead')
            and isinstance(_value(q), torch.Tensor) and _value(q).dtype == torch.float32
            and node.kwargs.get('training') is False and node.kwargs.get('need_weights') is True
            and node.kwargs.get('attn_mask') is None and node.kwargs.get('key_padding_mask') is None)


def _encoder_projection(node):
    # A Linear in F.linear / aten form can also result from an earlier FX pass.
    if node.target not in (F.linear, torch.ops.aten.linear.default, _linear._opoverload) and str(node.target) not in (
            '_dynamo_workaround.linear', '_dynamo_workaround.linear.default'):
        return None
    names = ('input', 'weight', 'bias')
    kwargs = dict(node.kwargs)
    # XPyTorch's functional wrapper also accepts the default out=None.
    if node.target is F.linear and kwargs.pop('out', None) is not None:
        return None
    if len(node.args) > 3 or set(kwargs) - set(names) or set(names[:len(node.args)]) & kwargs.keys():
        return None
    args = dict(zip(names, node.args), **kwargs)
    x, w, b = (args.get(k) for k in ('input','weight','bias'))
    a, weight = _value(x), _value(w)
    if not all(isinstance(t, torch.Tensor) and t.device.type == 'cuda' and t.dtype == torch.float32
               for t in (a, weight)) or a.ndim != 3 or weight.ndim != 2:
        return None
    if (a.device != weight.device or type(a.shape[-1]) is not int or
            any(type(s) is not int or s <= 0 for s in weight.shape) or a.shape[-1] != weight.shape[1]):
        return None
    if b is not None:
        bias = _value(b)
        if (not isinstance(bias, torch.Tensor) or bias.device != a.device or not bias.is_contiguous()
                or bias.ndim != 1 or type(bias.shape[0]) is not int or bias.shape[0] != weight.shape[0]):
            return None
        if bias.dtype != torch.float32:
            # The P800 functional Linear and its vendor lowering accept a
            # narrow bias with FP32 operands. aten.linear does not.
            if (bias.dtype not in (torch.float16, torch.bfloat16)
                    or not (node.target is F.linear or str(node.target) in (
                        '_dynamo_workaround.linear', '_dynamo_workaround.linear.default'))):
                return None
    n, k = weight.shape
    if b is not None and from_transformer_module(node, _SIGLIP_LAYER, _SIGLIP2_LAYER):
        return 'siglip_encoder', (x, w, b)
    if b is None and (n, k) == (768, 768) and from_transformer_module(node, _MODERN_ATTN):
        return 'modernbert_attention_output', (x, w, b)
    return None


def preserve_projection_order(gm):
    """Keep native Linear opaque through AOT, including before residual additions."""
    records = []
    for node in gm.graph.nodes:
        if node.op != 'call_function':
            continue
        if _siglip_pool(node):
            _lower_reviewed(_linear._opoverload, _linear)
            node.target = _pool_forward
            records.append(dict(kind='siglip_pool_projection', node=node.name))
            continue
        projection = _encoder_projection(node)
        if projection is not None:
            role, args = projection
            node.target, node.args, node.kwargs = _linear._opoverload, args, {}
            node.meta['f06_vendor_projection'] = True
            records.append(dict(kind='vendor_fp32_projection', role=role, node=node.name,
                                weight_shape=list(_value(args[1]).shape)))
    if records:
        gm.recompile()
    return records
