"""Delegate eligible contraction tiles to the installed FlagTree XPU runtime."""
from contextlib import contextmanager
from contextvars import ContextVar
from collections import Counter, OrderedDict
from dataclasses import dataclass
import math
import time

import torch
import triton
from triton.runtime import driver
from triton.runtime.autotuner import Autotuner

import ft_tiles

_current = ContextVar('kl3_ft_session', default=None)


def native(kind, a, w, bias):
    if kind in ('linear', 'linear_bias'):
        return torch.nn.functional.linear(a, w, bias)
    if kind == 'addmm':
        return torch.addmm(bias, a, w)
    return torch.bmm(a, w) if kind == 'bmm' else torch.mm(a, w)


@dataclass
class Product:
    kind: str
    x: torch.Tensor
    w: torch.Tensor
    bias: object

    def prepare(self):
        a, w, bias = self.x, self.w, self.bias
        if a.layout != torch.strided or w.layout != torch.strided or not a.is_contiguous():
            return 'layout'
        if a.dtype not in (torch.float16, torch.float32, torch.bfloat16) or w.dtype != a.dtype or w.device != a.device:
            return 'type'
        if a.ndim < 2 or w.ndim != (3 if self.kind == 'bmm' else 2):
            return 'rank'
        b = w.T if self.kind.startswith('linear') else w
        if not b.is_contiguous() and not b.transpose(-1, -2).is_contiguous():
            return 'rhs_stride'
        if a.size(-1) != b.size(-2):
            return 'inner_size'
        if self.kind == 'bmm' and (a.ndim != 3 or a.shape[0] != b.shape[0]):
            return 'planes'
        if self.kind in ('mm', 'addmm') and a.ndim != 2:
            return 'rank'
        n, k = b.size(-1), b.size(-2)
        if bias is not None and (bias.device != a.device or bias.dtype != a.dtype or
                                 bias.ndim != 1 or bias.numel() != n or not bias.is_contiguous()):
            return 'bias'
        if k % 16 or n % 16 or not a.numel() or not w.numel():
            return 'extent'
        self.planes = a.shape[0] if self.kind == 'bmm' else 1
        m = a.numel() // (k * self.planes)
        if self.planes > 65535 or max(a.numel(), b.numel(), self.planes*m*n) >= 2**31 - 1024:
            return 'index'
        self.m, self.k, self.n = m, k, n
        self.b, self.transposed = b, not b.is_contiguous()
        self.shape = (*a.shape[:-1], n)
        self.key = (self.kind, str(a.device), str(a.dtype), self.transposed, self.planes,
                    ft_tiles.row_class(m), n, k, tuple(t.data_ptr() % 16 for t in (a, w, bias) if t is not None),
                    torch.get_float32_matmul_precision(), torch.are_deterministic_algorithms_enabled())
        return None

    def reference(self):
        return native(self.kind, self.x, self.w, self.bias)

    def reserve(self):
        self.storage = self.x.new_full((math.prod(self.shape)+128,), -53)
        self.out = self.storage[64:-64].view(self.shape)

    def matches(self, ref):
        eps = {torch.float32: .0003, torch.float16: .003, torch.bfloat16: .016}[self.x.dtype]
        if not (bool((self.storage[:64] == -53).all()) and bool((self.storage[-64:] == -53).all())):
            raise RuntimeError("FlagTree contraction failed output guard")
        return (bool(torch.isfinite(self.out).all()) and
                torch.allclose(self.out.float(), ref.float(), atol=eps, rtol=eps))

    def apply(self, config):
        self.config = config
        if config.get('ORIGINAL'):
            return self.reference()
        if not hasattr(self, 'out'):
            self.out = self.x.new_empty(self.shape)
        ft_tiles.launch(self.x, self.b, self.out, self.bias, self.m, self.n, self.k,
                        self.planes, self.transposed, config)
        return self.out


class Invoke:
    """KernelInterface adapter. The tuner receives real Config objects and owns selection."""
    arg_names = ['request', 'family']

    fn = staticmethod(Product.apply)

    def run(self, request, family, **meta):
        return request.apply(meta)


def device_bench(call, quantiles):
    # Use FlagTree's synchronized XPU timer, not CUDA event estimates.
    return driver.active.get_benchmarker()(call, quantiles=quantiles, warmup=3, rep=12)


def select(request, menu, bench, report, owner):
    with owner.calibration():
        ref = request.reference()
    request.reserve()

    def timed(call, quantiles):
        with owner.calibration():
            return validated(call, quantiles)

    def validated(call, quantiles):
        # Include the vendor implementation in the same race. Reject wrong
        # results before benchmarking and check the red zones again after.
        request.out.fill_(float('nan'))
        call()
        vendor = request.config.get('ORIGINAL', False)
        checked = vendor or request.matches(ref)
        entry = dict(config=request.config, valid=checked)
        report['measurements'].append(entry)
        if not checked:
            return [math.inf]*3
        times = [float(v) for v in bench(call, quantiles)]
        if (not vendor and not request.matches(ref)) or len(times) != 3 or not all(
                math.isfinite(x) and x > 0 for x in times):
            entry['valid'] = False
            return [math.inf]*3
        entry['ms'] = times
        return times

    configs = menu if getattr(request,'fusion_only',False) else [triton.Config(dict(ORIGINAL=True)), *menu]
    if len(configs)==1:
        config=configs[0].all_kwargs()
        times=timed(lambda:request.apply(config),(.5,.2,.8))
        if not math.isfinite(times[0]):
            raise ValueError("FlagTree returned no usable kernel timing")
        report.update(winner=config,tried=1)
        return config,request.out.clone()
    tuner = Autotuner(Invoke(), Invoke.arg_names, configs, ['family'], None, None, do_bench=timed)
    # The cold validator uses real operands. Do not import unvalidated timing
    # entries or share a process-local choice with another model or session.
    tuner.cache_results = False
    out = tuner.run(request, request.key)
    winner = tuner.best_config
    if not math.isfinite(tuner.configs_timings[winner][0]):
        raise ValueError("FlagTree returned no usable kernel timing")
    report.update(winner=winner.all_kwargs(), tried=len(tuner.configs_timings))
    return winner.all_kwargs(), out if winner.kwargs.get('ORIGINAL') else out.clone()


class Session:
    request = Product

    def tune(self, req, menu, log):
        return select(req, menu, self.bench, log, self)

    def __init__(self, report, bench=device_bench, capacity=256, counter=lambda: 0):
        self.report, self.bench, self.capacity = report, bench, capacity
        self.counter = counter
        self.nested = False
        self.cache = OrderedDict()
        self.counts = Counter()
        self.events = []
        report.update(owner='triton.runtime.autotuner.Autotuner',
                      cache='per model process, guarded shape family', counters=self.counts,
                      tuning=self.events, generated=[], rewrites=Counter())

    @contextmanager
    def calibration(self):
        if self.nested:
            yield
            return
        self.counts['calibration_windows'] += 1
        before = self.counter()
        self.nested = True
        try:
            yield
        finally:
            self.nested = False
            self.counts['calibration_submissions'] += self.counter()-before

    def product(self, kind, x, w, bias):
        req = self.request(kind, x, w, bias)
        reason = req.prepare()
        if reason:
            self.counts['unsupported_'+reason] += 1
            return req.reference()
        key = req.key
        entry = self.cache.get(key)
        if entry is None:
            menu, total = ft_tiles.proposals(x, req.b, req.m, req.n, req.k, req.transposed,
                                             getattr(req, 'proposal_kind', kind))
            if hasattr(req, 'extend_menu'):
                menu = req.extend_menu(menu)
            log = dict(key=key, m=req.m, generated=total, offered=len(menu), measurements=[])
            self.events.append(log)
            if not menu:
                self.counts['no_legal_tile'] += 1
                cfg, out = dict(ORIGINAL=True), req.reference()
                log['reason'] = 'no compatible generated config'
            else:
                start = time.monotonic()
                cfg, out = self.tune(req, menu, log)
                log['tune_seconds'] = time.monotonic()-start
                if not log.get('restored'):
                    self.counts['ft_searches'] += 1
            entry = dict(cfg=cfg, verified={req.m}, rejected=set(), log=log)
            self.cache[key] = entry
            if len(self.cache) > self.capacity:
                self.cache.popitem(last=False)
                self.counts['evictions'] += 1
        else:
            self.cache.move_to_end(key)
            self.counts['hits'] += 1
            cfg = entry['cfg']
            if req.m in entry['rejected']:
                cfg = dict(ORIGINAL=True)
            if not cfg.get('ORIGINAL') and req.m not in entry['verified']:
                req.reserve()
                req.out.fill_(float('nan'))
                out = req.apply(cfg)
                with self.calibration():
                    check = req.reference()
                self.counts['new_extent_checks'] += 1
                if req.matches(check):
                    entry['verified'].add(req.m)
                    out = out.clone()
                else:
                    entry['rejected'].add(req.m)
                    entry['log'].setdefault('rejected_extents', []).append(req.m)
                    self.counts['rejected_extents'] += 1
                    cfg, out = dict(ORIGINAL=True), check
            else:
                out = req.apply(cfg)
        self.counts['vendor_calls' if cfg.get('ORIGINAL') else 'ft_calls'] += 1
        return out


@contextmanager
def session(report, *, factory=Session, **kwargs):
    item = factory(report, **kwargs)
    token = _current.set(item)
    try:
        yield item
    finally:
        _current.reset(token)
        item.cache.clear()


@torch.library.custom_op('kl3_f06::product', mutates_args=())
def contraction(x: torch.Tensor, w: torch.Tensor, bias: torch.Tensor | None, kind: str) -> torch.Tensor:
    owner = _current.get()
    if owner is None:
        raise RuntimeError('FlagTree contraction executed outside its model session')
    return owner.product(kind, x, w, bias)


@contraction.register_fake
def fake_product(x, w, bias, kind):
    n = w.size(0) if kind.startswith('linear') else w.size(-1)
    return x.new_empty((*x.shape[:-1], n))


def delegate(gm, examples, *, cpu_test=False):
    """Replace only checked pure contraction overloads, never an out=, scaled or mutating call."""
    import copy
    import operator
    owner = _current.get()
    if owner is None:
        raise RuntimeError('Missing FlagTree tuning scope')
    if not cpu_test and not any(torch.is_tensor(t) and t.is_cuda for t in examples):
        return gm
    if torch.is_autocast_enabled('cuda') or any('autocast' in str(n.target) for n in gm.graph.nodes):
        owner.counts['autocast_graphs'] += 1
        return gm
    # Preserve original targets for other F06 trials and eager references.
    clone = torch.fx.GraphModule(gm, copy.deepcopy(gm.graph))
    for node in list(clone.graph.nodes):
        if node.op not in ('call_method','call_function'):
            continue
        op = node.target
        args = node.args
        kw = dict(node.kwargs)
        if 'out' in kw:
            continue
        linear = (op in (torch.nn.functional.linear, torch.ops.aten.linear.default, torch.ops.aten.linear)
                  or str(op) in ('_dynamo_workaround.linear','_dynamo_workaround.linear.default'))
        bias = None
        if linear or op in (torch.addmm, torch.ops.aten.addmm.default, 'addmm'):
            names = ('input','weight','bias') if linear else ('input','mat1','mat2')
            if len(args)>3 or any(k in kw for k in names[:len(args)]):
                continue
            values = dict(zip(names,args), **kw)
            if not linear:
                if any(type(values.get(k,1)) not in (int,float) or values.get(k,1)!=1 for k in ('alpha','beta')):
                    continue
                for k in ('alpha','beta'):
                    values.pop(k,None)
            if set(values)-set(names) or not set(names[:2 if linear else 3])<=values.keys():
                continue
            if linear:
                x, w, bias = values['input'],values['weight'],values.get('bias')
                kind = 'linear' if bias is None else 'linear_bias'
            else:
                x, w, bias = values['mat1'],values['mat2'],values['input']
                kind = 'addmm'
        elif op in (torch.mm,torch.bmm,torch.matmul,operator.matmul,torch.ops.aten.matmul.default,
                    torch.ops.aten.mm.default,torch.ops.aten.bmm.default,'mm','bmm','matmul'):
            if len(args)!=2 or kw:
                continue
            x, w = args
            kind = 'bmm' if op in (torch.bmm, torch.ops.aten.bmm.default, 'bmm') else 'mm'
        else:
            continue
        if not all(isinstance(v,torch.fx.Node) for v in (x,w)) or (bias is not None and not isinstance(bias,torch.fx.Node)):
            continue
        a, b = [v.meta.get('example_value', v.meta.get('val')) for v in (x,w)]
        if not all(torch.is_tensor(v) and v.dtype in (torch.float32,torch.float16,torch.bfloat16)
                   and v.layout==torch.strided for v in (a,b)) or a.dtype!=b.dtype:
            continue
        if kind == 'mm' and (a.ndim,b.ndim)!=(2,2):
            continue
        if kind == 'bmm' and (a.ndim,b.ndim)!=(3,3):
            continue
        if kind not in ('mm','bmm') and (b.ndim!=2 or a.ndim<2):
            continue
        node.op = 'call_function'
        node.target = torch.ops.kl3_f06.product.default
        node.args = (x,w,bias,kind)
        node.kwargs = {}
        owner.report['rewrites'][kind] += 1
    clone.graph.lint()
    clone.recompile()
    return clone
