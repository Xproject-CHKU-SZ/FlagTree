"""KL3 paired outputs on identical inputs"""
from pathlib import Path
HERE = Path(__file__).resolve().parent

import triton
import torch
import triton.language as tl

import torch.nn.functional as F
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor
@triton.jit
def normalization(a,o,N:tl.constexpr,R:tl.constexpr,REWRITE:tl.constexpr):
    rows=tl.program_id(0)*R+tl.arange(0,R)
    ix=rows[:,None]*N+tl.arange(0,N)[None,:]
    x=tl.load(a+ix).to(tl.float32)
    m=tl.sum(x,1)/N
    d=x-m[:,None]
    v=tl.sum(d*d,1)/N
    if REWRITE:scale=1./tl.sqrt(v[:,None]+.001)
    else:scale=tl.rsqrt(v[:,None]+.001)
    tl.store(o+ix,d*scale)


def rsqrt():
    m,n=512,1024
    x=torch.randn(m,n,generator=torch.Generator().manual_seed(61)).bfloat16()
    want=F.layer_norm(x.float(),(n,),eps=.001);x=x.cuda();rows=[]
    for sdnn,alt in [(True,False),(True,True),(False,False)]:
        y=torch.full((m,n),float('nan'),device='cuda')
        try:
            normalization[(m//8,)](x,y,n,8,alt,num_warps=8,num_stages=1,is_sdnn=sdnn)
            err=abs(y.cpu()-want);rows.append(dict(sdnn=sdnn,alternate=alt,bad=int((~torch.isclose(y.cpu(),want,atol=.0003,rtol=.0003)).sum()),max_abs=float(err.max())))
        except Exception as e:rows.append(dict(sdnn=sdnn,alternate=alt,error=str(e)[-1500:]))
    return rows


probe = rsqrt


def matches(q, log, expected):
    return "undefined symbol: xpu::math_rsqrt" in q[0].get("error","") and q[2].get("bad")==0
