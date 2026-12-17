"""Diagnostic variant matching the rank-2 mask and two 2D outputs. Not the original captured model kernel."""
import triton
import triton.language as tl
@triton.jit
def _pool2(x, mask, num, den, N:tl.constexpr, R:tl.constexpr, X:tl.constexpr, OUTMASK:tl.constexpr):
    idx=tl.program_id(0)*X+tl.arange(0,X)[:,None]
    j=tl.arange(0,R)[None,:]
    live=(j<N)&(idx<6144)
    v=tl.load(x+idx%384+384*j+384*N*(idx//384),live,eviction_policy='evict_first',other=0.)
    m=tl.load(mask+j+N*(idx//384),live,eviction_policy='evict_last',other=0).to(tl.float32)
    n=tl.sum(tl.where(live,v*m,0.),1)[:,None]
    d=tl.sum(tl.where(live,m,0.),1)[:,None]
    if OUTMASK:
        tl.store(num+idx,n,idx<6144)
        tl.store(den+idx,d,idx<6144)
    else:
        tl.store(num+idx,n)
        tl.store(den+idx,d)
