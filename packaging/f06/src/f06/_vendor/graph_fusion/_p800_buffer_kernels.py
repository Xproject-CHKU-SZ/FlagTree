"""Device implementations of compact, read-only table banks and fused tile regions."""
import torch
import triton
import triton.language as tl
import triton.experimental.tle as tle
from torch._inductor.lowering import register_lowering, fallback_handler

from ._storage_layout import writable_strides


@tle.raw.dialect('xpu3',file='_p800_buffer_tiles.xpu')
def kl3_signed_half_mix(x,b,m,y,layer,rows,heads,tokens,width,x0,x1,x2,y0,y1,y2,pid,programs):
    ...


@triton.jit
def _signed_half_mix(X,B,M,Y,L:tl.constexpr,R:tl.constexpr,H:tl.constexpr,T:tl.constexpr,
                     D:tl.constexpr,X0:tl.constexpr,X1:tl.constexpr,X2:tl.constexpr,
                     Y0:tl.constexpr,Y1:tl.constexpr,Y2:tl.constexpr,N:tl.constexpr):
    tle.raw.call(kl3_signed_half_mix,(X,B,M,Y,tl.full((),L,tl.int32),tl.full((),R,tl.int32),
        tl.full((),H,tl.int32),tl.full((),T,tl.int32),tl.full((),D,tl.int32),
        tl.full((),X0,tl.int32),tl.full((),X1,tl.int32),tl.full((),X2,tl.int32),
        tl.full((),Y0,tl.int32),tl.full((),Y1,tl.int32),tl.full((),Y2,tl.int32),
        tl.program_id(0),tl.full((),N,tl.int32)))


lib=torch.library.Library('flagtree_p800','FRAGMENT')


def _register(schema,device,fake):
    name=lib.define(schema)
    lib.impl(name,device,'CUDA')
    torch.library.register_fake('flagtree_p800::'+name)(fake)
    op=getattr(torch.ops.flagtree_p800,name).default
    register_lowering(op,type_promotion_kind=None)(fallback_handler(op,add_to_fallback_set=False))
    return op


def bank_meta(freqs,positions):
    return (positions.new_empty((len(freqs),2,positions.numel(),2*freqs[0].numel())),
            positions.new_empty((len(freqs),),dtype=torch.int32))


def table_bank(freqs,positions):
    # Compare the actual operands on every invocation. Distinct placeholders can
    # change independently on subsequent calls and inference tensors need not
    # have version counters. No specialization survives beyond this invocation.
    keys=torch.stack([x.reshape(-1) for x in freqs]).cpu().view(torch.uint8).numpy()
    bank,mapping=bank_meta(freqs,positions)
    groups={}
    ids=[]
    for f,k in zip(freqs,keys):
        key=k.tobytes()
        if key not in groups:
            idx=groups[key]=len(groups)
            angle=torch.ops.flagtree_p800.precision_matmul.default(
                f.reshape(1,-1,1),positions.reshape(1,1,-1),'matmul')
            table=angle[0].t().repeat(1,2)
            torch.cos(table,out=bank[idx,0])
            torch.sin(table,out=bank[idx,1])
        ids.append(groups[key])
    mapping.copy_(torch.tensor(ids,dtype=torch.int32,device='cpu'))
    return bank,mapping


bank_op=_register('compact_trig_bank(Tensor[] freqs, Tensor positions) -> (Tensor, Tensor)',table_bank,bank_meta)


def mix_meta(x,bank,mapping,idx,stride):
    return torch.empty_strided(x.shape,stride,dtype=x.dtype,device=x.device)


def mix(x,bank,mapping,idx,stride):
    y=mix_meta(x,bank,mapping,idx,stride)
    b,h,t,d=x.shape
    if x.stride(-1)!=1:
        x=x.contiguous()
    grid=min(12,b*h*t)
    _signed_half_mix[(grid,)](x,bank,mapping,y,idx,b*h*t,h,t,d,*x.stride()[:-1],*stride[:-1],grid,
                              num_warps=4,num_stages=1)
    return y


mix_op=_register('signed_half_mix(Tensor x, Tensor bank, Tensor mapping, int idx, int[] stride) -> Tensor',mix,mix_meta)
writable_strides(mix_op, 'stride', (-1,))

