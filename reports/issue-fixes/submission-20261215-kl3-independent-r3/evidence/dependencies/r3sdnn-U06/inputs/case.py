"""Compare SDNN and cluster on one 2048×2048 affine LayerNorm kernel."""
from pathlib import Path
HERE = Path(__file__).resolve().parent

import triton
import torch
import triton.language as tl

import torch.nn.functional as F
@triton.jit
def k_ln2(a_ptr, w_ptr, b_ptr, o_ptr, N, BLK_R: tl.constexpr, BLK_C: tl.constexpr):
    pid = tl.program_id(0)
    r = pid * BLK_R + tl.arange(0, BLK_R)
    acc = tl.zeros([BLK_R, BLK_C], tl.float32)
    accsq = tl.zeros([BLK_R, BLK_C], tl.float32)
    for off in range(0, N, BLK_C):
        c = off + tl.arange(0, BLK_C)
        x = tl.load(a_ptr + r[:, None] * N + c[None, :])
        acc += x
        accsq += x * x
    mean = tl.sum(acc, 1, keep_dims=True) / N
    var = tl.sum(accsq, 1, keep_dims=True) / N - mean * mean
    rstd = 1.0 / tl.sqrt(var + 1e-5)
    for off in range(0, N, BLK_C):
        c = off + tl.arange(0, BLK_C)
        idx = r[:, None] * N + c[None, :]
        x = tl.load(a_ptr + idx)
        y = (x - mean) * rstd
        y = y * tl.load(w_ptr + c)[None, :] + tl.load(b_ptr + c)[None, :]
        tl.store(o_ptr + idx, y)


def probe():
    m,n,r=2048,2048,16
    gen=torch.Generator().manual_seed(61)
    x=torch.randn(m,n,generator=gen).cuda()
    weight=torch.randn(n,generator=gen).cuda()
    bias=torch.randn(n,generator=gen).cuda()
    ref=F.layer_norm(x,(n,),weight,bias,1e-5)
    rows=[]
    for sdnn in (False,True):
        y=torch.full_like(x,float("nan"))
        k_ln2[(m//r,)](x,weight,bias,y,n,r,256,num_warps=8,num_stages=1,is_sdnn=sdnn)
        rows.append({"sdnn":sdnn,"max_abs":float((y-ref).abs().max())})
    return rows


def matches(q, log, expected):
    return q[0]["max_abs"] < .0003 and q[1]["max_abs"] > .01
