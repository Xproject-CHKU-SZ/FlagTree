"""Runtime for projection epilogues and residual normalization on real KL3 row counts."""
from collections import Counter
from contextvars import ContextVar
from functools import lru_cache
from threading import local

import torch
from torch.nn import functional as F
from triton.experimental.graph_fusion._p800_linear_sdk import _Plan, _Unsupported, _BIAS, _GELU_BIAS, _library

import ft_tiles
from ft_runtime import _current, Product, select
from model_policy import digest
import row_kernel

active=ContextVar('kl3_extent_runtime')
_thread=local()


def descriptor(device,stream,m,k,n,gelu):
    # A mutable bias pointer may be set only on this thread and stream.
    if not hasattr(_thread,'get'):
        @lru_cache(maxsize=64)
        def create(device,stream,m,k,n,gelu):
            return _Plan(m,k,n,_GELU_BIAS if gelu else _BIAS)
        _thread.get=create
    return _thread.get(device,stream,m,k,n,gelu)


class HalfWriteback(Product):
    """Keep native FP16 mm -> FP16 bias rounding within a single tile."""
    fusion_only=True

    def apply(self,cfg):
        self.config=cfg
        ft_tiles.launch(self.x,self.b,self.out,self.bias,self.m,self.n,self.k,1,
                        self.transposed,cfg,family_grid=True,round_mm=True)
        return self.out


def native_write(x,w,b,gelu,out):
    # Preserve the native Linear contract for unsupported widths/layouts.
    out.copy_(F.linear(x,w,b))
    if gelu:
        torch.ops.aten.gelu.out(out,approximate='none',out=out)
    return out


def safe_index(m,k,n):
    if min(m,k,n)<=0:
        return False
    # Include masked rows of the last tile, even at a power-of-two boundary.
    return max((ft_tiles.row_class(m)+1024)*max(k,n),k*n)<2**31-1024


class Runtime:
    """Only immutable decisions are cached. No activations or model parameters are retained."""
    def __init__(self,report):
        self.config={}
        self.resolved={}
        self.counts=Counter()
        self.report=report
        report.update(counts=self.counts,checks=[],tiles=[],norms={},images={})
        self.state=None

    def bind(self):
        owner=_current.get()
        if owner is None:
            raise ValueError('No live FlagTree session')
        if self.state is not None and self.state is not owner:
            raise ValueError('A different tuning session owns these configurations')
        self.state=owner
        return active.set(self)

    def norm(self,x,y,w,b,eps,dual,out):
        width=x.shape[-1]
        if (x.shape!=y.shape or width not in range(64,769,64) or not 0<x.numel()<2**31-64*width
                or w.shape!=(width,) or b.shape!=w.shape or x.dtype not in (torch.float16,torch.float32)
                or out.shape!=x.shape or torch.is_grad_enabled()
                or any(not t.is_cuda or t.device!=x.device or t.dtype!=x.dtype or not t.is_contiguous()
                       or t.is_neg() or t.is_conj() for t in (x,y,w,b,out))):
            raise ValueError('Residual row ABI mismatch')
        key=str((width,str(x.dtype),eps,dual))
        if key not in self.report['norms']:
            with self.state.calibration():
                self.report['norms'][key]=row_kernel.verify(width,x.dtype,eps,dual)
        side=torch.empty_like(x) if dual else None
        image=row_kernel.launch(x,y,w,b,out,side,eps,dual).hash
        if image!=self.report['norms'][key]['image']:
            raise ValueError('The live row kernel differs from its guarded image')
        self.counts['dual' if dual else 'single']+=1
        return (out,side) if dual else out

    def half_config(self,req):
        # Keyed by the FlagTree row class. Exact extents are still checked below.
        owner=self.state
        sig=digest(('fp16-rounded-writeback-v1',req.key))
        if sig not in self.config:
            menu,total=ft_tiles.proposals(req.x,req.b,req.m,req.n,req.k,req.transposed,'linear_bias')
            log=dict(key=sig,rows=req.m,n=req.n,k=req.k,offered=len(menu),generated=total,measurements=[])
            self.report['tiles'].append(log)
            cfg=None
            seed=owner.seeds.get(sig)
            allowed=[v.all_kwargs() for v in menu]
            if seed in allowed:
                cfg=allowed[allowed.index(seed)]
                self.counts['restored_tiles']+=1
                log.update(winner=cfg,restored=True)
            elif menu:
                try:
                    cfg,_=select(req,menu,owner.bench,log,owner)
                except ValueError as exc:
                    if str(exc)!='FlagTree returned no usable kernel timing':
                        raise
                    log['reason']=str(exc)
            if cfg is not None:
                owner.exported[sig]=cfg
            self.config[sig]=cfg
        else:
            self.counts['tile_hits']+=1
        return self.config[sig]

    def resolve(self,x,w,b,gelu,m,k,n,stream):
        req=HalfWriteback('linear_bias',x,w,b)
        if req.prepare() or not safe_index(m,k,n):
            return None
        log=dict(m=m,k=k,n=n,gelu=gelu,dtype=str(x.dtype),passed=False)
        self.report['checks'].append(log)
        cfg=None
        if x.dtype==torch.float16:
            if gelu:
                raise ValueError('Keep the FP16 activation boundary')
            cfg=self.half_config(req)
            if not cfg:
                log['reason']='no legal validated tile'
                return None
        elif x.dtype==torch.float32 and _library() is not None:
            cfg={'SDK':True}
        else:
            log['reason']='unavailable writeback'
            return None
        req.reserve()
        req.out.fill_(float('nan'))
        ref=req.reference()
        if gelu:
            ref=F.gelu(ref,approximate='none')
        try:
            if cfg.get('SDK'):
                descriptor(x.device,stream,m,k,n,gelu).run(x,w,b,req.out,stream)
            else:
                req.apply(cfg)
        except _Unsupported:
            log['reason']='unsupported descriptor'
            return None
        if not req.matches(ref):
            log['reason']='actual operand error'
            return None
        log.update(passed=True,guards=True,implementation='sdk' if cfg.get('SDK')else 'tile')
        return cfg

    def linear(self,x,w,b,gelu,out):
        if (x.ndim<2 or w.ndim!=2 or b.shape!=(w.shape[0],) or x.shape[-1]!=w.shape[1]
                or out.shape!=(*x.shape[:-1],w.shape[0]) or torch.is_grad_enabled()
                or torch.is_autocast_enabled('cuda') or not x.is_cuda
                or any(t.dtype!=x.dtype or t.device!=x.device for t in (w,b,out))):
            raise ValueError('Linear ABI mismatch')
        if any(not t.is_contiguous() or t.is_neg() or t.is_conj() for t in (x,w,b,out)):
            self.counts['layout_fallback']+=1
            return native_write(x,w,b,gelu,out)
        n,k=w.shape
        m=x.numel()//k
        stream=torch._C._cuda_getCurrentRawStream(x.device.index)
        key=(x.device,stream,x.dtype,m,k,n,gelu,tuple(t.data_ptr()%16 for t in (x,w,b,out)))
        if key not in self.resolved:
            with self.state.calibration():
                self.resolved[key]=self.resolve(x,w,b,gelu,m,k,n,stream)
            self.counts['miss']+=1
        else:
            self.counts['hit']+=1
        cfg=self.resolved[key]
        if cfg and cfg.get('ATEN_OUT'):
            self.counts['addmm_out']+=1
            return self.addmm_out(x,w,b,out)
        if cfg is None:
            self.counts['native_fallback']+=1
            return native_write(x,w,b,gelu,out)
        if cfg.get('SDK'):
            descriptor(x.device,stream,m,k,n,gelu).run(x,w,b,out,stream)
            self.counts['sdk_gelu' if gelu else 'sdk_bias']+=1
        else:
            image=ft_tiles.launch(x,w.t(),out,b,m,n,k,1,True,cfg,family_grid=True,round_mm=True)
            self.report['images'].setdefault(image.hash,dict(min_m=m,max_m=m,k=k,n=n))
            rec=self.report['images'][image.hash]
            rec.update(min_m=min(m,rec['min_m']),max_m=max(m,rec['max_m']))
            self.counts['tile_bias']+=1
        return out
