"""Build independent precision proposals from frozen parameters, before narrowing."""
import copy

import torch
from torch import nn
from torch.nn import functional as F


class PackedLinear(nn.Module):
    """FP16 storage. The candidate controls the arithmetic, not the public dtype."""

    def __init__(self, layer):
        super().__init__()
        self.in_features = layer.in_features
        self.out_features = layer.out_features
        self.weight = nn.Parameter(layer.weight.detach().half(), requires_grad=False)
        self.bias = None if layer.bias is None else nn.Parameter(layer.bias.detach().half(), requires_grad=False)
        self.half_math = False
        self.eval()

    def forward(self, x):
        if self.half_math:
            return F.linear(x.half(), self.weight, self.bias).to(x.dtype)
        return F.linear(x, self.weight.to(x.dtype), None if self.bias is None else self.bias.to(x.dtype))


def _exact(v):
    return bool(torch.isfinite(v).all() and
                torch.equal(v.view(torch.int32), v.half().float().view(torch.int32)))


def pack_source(master):
    """Return a *copy*. Do not change user modules, the oracle, or the default path."""
    model = getattr(master, 'model', None)
    if not isinstance(model, nn.Module) or model.training:
        return None, dict(reason='not an inference module')
    params = list(model.named_parameters(remove_duplicate=False))
    if not params or any(p.dtype != torch.float32 or p.requires_grad or p.layout != torch.strided
                         or p.is_meta for _, p in params):
        return None, dict(reason='requires frozen dense FP32 source')
    # Include buffers when checking ties. Replacing a tied Parameter changes
    # program semantics even when the two tensors happen to have equal values.
    tensors = [p for _, p in params] + [b for _, b in model.named_buffers(remove_duplicate=False)]
    if any(t.layout != torch.strided or t.is_meta for t in tensors):
        return None, dict(reason='unsupported storage')
    stores = [(t.device, t.untyped_storage()._cdata) for t in tensors if t.numel()]
    if len(stores) != len(set(stores)):
        return None, dict(reason='tied or aliased state')
    if any(m.training or m._forward_hooks or m._forward_pre_hooks for m in model.modules()):
        return None, dict(reason='mutable or hooked module')
    try:
        clone = copy.deepcopy(master)
    except (TypeError, copy.Error):
        return None, dict(reason='source cannot be copied independently')
    if clone is master or clone.model is model or set(model.modules()).intersection(clone.model.modules()):
        return None, dict(reason='copy shares modules')
    original = set(stores)
    if any((t.device, t.untyped_storage()._cdata) in original for t in
           (*clone.model.parameters(), *clone.model.buffers()) if t.numel()):
        return None, dict(reason='copy shares storage')
    stack = []
    packed, outside = [], []
    for path, module in list(clone.model.named_modules()):
        if isinstance(module, (nn.ModuleList, nn.Sequential)) and len(module) > 1:
            stack.append(path + '.' if path else '')
        if not path or type(module) is not nn.Linear or 'forward' in vars(module):
            continue
        values = [p.detach().cpu() for p in module.parameters()]
        if not all(_exact(x) for x in values):
            continue
        low = PackedLinear(module)
        if not all(torch.equal(x.view(torch.int32), p.detach().cpu().float().view(torch.int32))
                   for x, p in zip(values, low.parameters())):
            continue
        parent, _, key = path.rpartition('.')
        setattr(clone.model.get_submodule(parent), key, low)
        packed.append(path)
        if not any(path.startswith(prefix) for prefix in stack):
            outside.append(path)
    if not packed:
        return None, dict(reason='no lossless linear storage')
    fp16 = sum(p.numel() for p in clone.model.parameters() if p.dtype == torch.float16)
    return clone, dict(packed=packed, outside=outside, fp16_storage=fp16,
                       fp32_storage=sum(p.numel() for _, p in params) - fp16)


def schedules(info):
    """Small structural search space. Avoid duplicate assignments."""
    if not info.get('packed'):
        return {}
    choices = {'packed_wide': ()}
    if 0 < len(info['outside']) < len(info['packed']):
        choices['packed_outer'] = tuple(info['outside'])
    choices['packed_half'] = tuple(info['packed'])
    return choices


def instantiate(packed, low_paths):
    # Separate module attributes and buffers. Share only frozen, newly packed
    # candidate parameters, never the input adapter or FP32 reference storage.
    model = copy.deepcopy(packed, {id(p): p for p in packed.model.parameters()})
    for path in low_paths:
        layer = model.model.get_submodule(path)
        if not isinstance(layer, PackedLinear):
            raise ValueError('unavailable compute region')
        layer.half_math = True
    return model
