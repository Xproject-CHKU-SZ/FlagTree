"""FlagTree owns kernel proposals, guards, timing and the reusable winner per shape family."""
from functools import lru_cache
import math
import torch
import triton
import ft_tiles
from ft_runtime import Product, Session, _current
from model_policy import digest
from torch.nn import functional as F


@lru_cache(maxsize=64)
def _descriptor(device, stream, m, k, n, gelu):
    from triton.experimental.graph_fusion._p800_linear_sdk import _Plan, _GELU_BIAS, _BIAS
    return _Plan(m, k, n, _GELU_BIAS if gelu else _BIAS)


class JointProduct(Product):
    """A fused SDK writeback competes in the same guarded FlagTree trial as ordinary tiles."""
    @property
    def proposal_kind(self):
        return 'linear_bias' if self.kind == 'linear_gelu' else self.kind

    def reference(self):
        if self.kind == 'linear_gelu':
            return F.gelu(F.linear(self.x, self.w, self.bias), approximate='none')
        return super().reference()

    def extend_menu(self, menu):
        if self.kind not in ('linear_bias','linear_gelu') or not self.x.is_cuda:
            return menu
        if self.x.dtype != torch.float32 or not self.w.is_contiguous() or self.bias is None:
            return menu
        from triton.experimental.graph_fusion._p800_linear_sdk import _library
        if _library() is None:
            return menu
        return [triton.Config(dict(SDK=True)), *menu]

    def apply(self, config):
        self.config = config
        if config.get('ORIGINAL'):
            return self.reference()
        if not hasattr(self, 'out'):
            self.out = self.x.new_empty(self.shape)
        if config.get('SDK'):
            from triton.experimental.graph_fusion._p800_linear_sdk import _Unsupported
            try:
                with torch.cuda.device_of(self.x):
                    stream = torch._C._cuda_getCurrentRawStream(self.x.device.index)
                    plan = _descriptor(self.x.device, stream, self.m, self.k, self.n, self.kind == 'linear_gelu')
                    plan.run(self.x, self.w, self.bias, self.out, stream)
            except _Unsupported:
                # Keep an unsupported descriptor out of the menu, even if the
                # original reference would pass. Execution errors propagate.
                if hasattr(self, 'storage'):
                    self.out.fill_(float('nan'))
                    return self.out
                raise ValueError('Unsupported SDK writeback')
        else:
            ft_tiles.launch(self.x, self.b, self.out, self.bias, self.m, self.n, self.k,
                            self.planes, self.transposed, config, family_grid=True)
            if self.kind == 'linear_gelu':
                torch.ops.aten.gelu.out(self.out, approximate='none', out=self.out)
        return self.out


class JointSession(Session):
    request = JointProduct

    def __init__(self, report, **kwargs):
        super().__init__(report, **kwargs)
        self.seeds = {}
        self.exported = {}
        report['kernel_choices'] = self.exported

    def tune(self, req, menu, log):
        # A saved winner must still belong to the current FlagTree menu.
        # Only a successful released task with a matching device, code, and
        # input stream can provide seeds. Never deserialize executable objects.
        key = digest(req.key)
        cfg = self.seeds.get(key)
        allowed = [triton.Config(dict(ORIGINAL=True)).all_kwargs(), *(v.all_kwargs() for v in menu)]
        if cfg is not None and cfg in allowed:
            self.counts['seed_trials'] += 1
            cfg = allowed[allowed.index(cfg)]
            with self.calibration():
                ref = req.reference()
            if cfg.get('ORIGINAL'):
                out = ref
                ok = True
            else:
                req.reserve()
                req.out.fill_(float('nan'))
                out = req.apply(cfg)
                ok = req.matches(ref)
                if ok:
                    out = out.clone()
            if ok:
                self.counts['seed_hits'] += 1
                log.update(restored=True, winner=cfg, tried=0)
                self.exported[key] = cfg
                return cfg, out
        cfg, out = super().tune(req, menu, log)
        self.exported[key] = cfg
        return cfg, out


def project(x, w, bias, gelu):
    if torch.is_grad_enabled() or torch.is_autocast_enabled(x.device.type):
        raise ValueError('Inference projection requires matching parameter and activation precision')
    session = _current.get()
    if not isinstance(session, JointSession):
        raise RuntimeError('Missing joint tuning session')
    return session.product('linear_gelu' if gelu else 'linear_bias' if bias is not None else 'linear',
                           x, w, bias)
