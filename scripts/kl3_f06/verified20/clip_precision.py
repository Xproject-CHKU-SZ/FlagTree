"""M57. Keep source-only parameters intact and store exact linear weights as half."""
import torch
from torch import nn
from torch.nn import functional as F

MODEL = 'openai/clip-vit-large-patch14'
REV = '32bd64288804d66eefd0ccbe215aa642df71cc41'


class PackedLinear(nn.Module):
    """Static inference module, with explicit parameter storage and compute dtypes."""
    def __init__(self, original, low_compute=False):
        super().__init__()
        self.weight = nn.Parameter(original.weight.detach().half(), requires_grad=False)
        self.bias = (None if original.bias is None else
                     nn.Parameter(original.bias.detach().half(), requires_grad=False))
        self.in_features = original.in_features
        self.out_features = original.out_features
        self.low_compute = low_compute
        self.eval()

    def forward(self, x):
        if self.low_compute:
            return F.linear(x.half(), self.weight, self.bias).float()
        return F.linear(x, self.weight.float(), None if self.bias is None else self.bias.float())


def pack_clip(model, identity, *, half_projections=False):
    if identity != (MODEL, REV) or model.training:
        raise ValueError('Only the pinned inference graph is supported')
    if type(model).__name__ != 'CLIPModel' or model.config.vision_config.image_size != 224:
        raise ValueError('CLIP architecture or resolution changed')
    tensors = list(model.parameters())
    if any(p.requires_grad or p.dtype != torch.float32 for p in tensors):
        raise ValueError('Need the original frozen source before parameter conversion')
    if len(tensors) != len({p.data_ptr() for p in tensors}):
        raise ValueError('Shared parameter storage requires an alias review')
    # A half-to-float round trip must reproduce every packed parameter exactly.
    # Compare on CPU to avoid bringing vendor casts into the storage decision.
    saved, protected, projected = [], [], []
    for path, layer in list(model.named_modules()):
        if type(layer) is not nn.Linear or layer.training or layer._forward_hooks or layer._forward_pre_hooks:
            continue
        values = [t.detach().cpu() for t in layer.parameters()]
        if not all(torch.isfinite(x).all() and torch.equal(x.view(torch.int32),
                   x.half().float().view(torch.int32)) for x in values):
            protected.append(path)
            continue
        half = half_projections and path in ('visual_projection', 'text_projection')
        packed = PackedLinear(layer, half)
        for actual, ref in zip(packed.parameters(), values):
            if not torch.equal(actual.detach().cpu().float().view(torch.int32), ref.view(torch.int32)):
                raise AssertionError('Device parameter conversion changed '+path)
        parent, _, name = path.rpartition('.')
        setattr(model.get_submodule(parent), name, packed)
        saved.append(path)
        if half:
            projected.append(path)
    total = sum(p.numel() for p in model.parameters())
    half_count = sum(p.numel() for p in model.parameters() if p.dtype == torch.float16)
    if not saved or not 0 < half_count < total:
        raise ValueError('Expected mixed weight storage')
    return dict(mode='mixed', fp16_parameters=half_count, fp32_parameters=total-half_count,
                exact_half_linears=saved, protected_linears=protected, fp16_compute=projected,
                remaining_arithmetic='FP32', source_revision=REV, final_output='FP16')
