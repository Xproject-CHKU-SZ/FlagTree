"""Small, deterministic KL3 witnesses shared by the issue entry points."""
import triton
import triton.language as tl
from triton.language.extra.xpu import libdevice
import triton.experimental.tle.language as tle

@triton.jit
def point(a,b,o, n:tl.constexpr, B:tl.constexpr, op:tl.constexpr):
    i=tl.program_id(0)*B+tl.arange(0,B)
    x=tl.load(a+i).to(tl.float32)
    if op==0: z=tl.math.exp2(x)
    elif op==1: z=x+tl.load(b+i%n)
    elif op==2: z=x/(1.+tl.exp(-x))
    elif op==3: z=1./(1.+tl.exp(-x))
    elif op==4: z=tl.exp(x)
    elif op==5: z=libdevice.exp(x)
    elif op==6: z=x*0.5*(1.+libdevice.erf(x*0.7071067811865476))
    else: z=x
    tl.store(o+i,z)

@triton.jit
def norm(a,o,N:tl.constexpr,R:tl.constexpr,KEEP:tl.constexpr,MODE:tl.constexpr):
    r=tl.program_id(0)*R+tl.arange(0,R)
    c=tl.arange(0,N)
    ix=r[:,None]*N+c[None,:]
    x=tl.load(a+ix).to(tl.float32)
    if MODE==1:
        s=tl.sum(x*x,1)
        tl.store(o+r,s)
    elif KEEP:
        m=tl.sum(x,1,keep_dims=True)/N
        delta=x-m
        v=tl.sum(delta*delta,1,keep_dims=True)/N
        tl.store(o+ix,delta*tl.rsqrt(v+0.001))
    else:
        m=tl.sum(x,1)/N
        delta=x-m[:,None]
        v=tl.sum(delta*delta,1)/N
        tl.store(o+ix,delta*tl.rsqrt(v[:,None]+0.001))

@triton.jit
def gm_mask(a,o,N:tl.constexpr,B:tl.constexpr,CLAMP:tl.constexpr):
    i=tl.arange(0,B)
    if CLAMP:
        addr=tl.where(i<N,i,0)
    else: addr=i
    v=tl.load(a+addr,mask=i<N,other=0.)
    tl.store(o,tl.sum(v,0))

@triton.jit
def local_tile(desc, out, N:tl.constexpr, B:tl.constexpr, R:tl.constexpr, MODE:tl.constexpr):
    buf=tle.gpu.alloc([R,B],dtype=desc.dtype,scope=tle.gpu.lmem)
    r=tl.broadcast_to(tl.arange(0,R)[:,None],(R,B))
    c=tl.broadcast_to(tl.arange(0,B)[None,:],(R,B))
    p=tle.gpu.local_ptr(buf,(r,c))
    tl.store(p,tl.full((R,B),7,tl.float32).to(desc.dtype))
    tle.gpu.copy(desc,buf,[R,B],[0,0])
    if MODE==1: x=tl.load(p,mask=c<N,other=0.)
    else: x=tl.load(p)
    if MODE==0: x=tl.where(c<N,x,0.)
    if MODE==3: tl.store(out+tl.arange(0,B),tl.sum(x.to(tl.float32),0))
    else: tl.store(out+tl.arange(0,R),tl.sum(x.to(tl.float32),1))

@triton.jit
def nested(desc,out,N:tl.constexpr,B:tl.constexpr,R:tl.constexpr, end):
    buf=tle.gpu.alloc([1,B],dtype=desc.dtype,scope=tle.gpu.lmem)
    c=tl.arange(0,B)
    rr=tl.full((1,B),0,tl.int32)
    cc=tl.broadcast_to(c[None,:],(1,B))
    p=tle.gpu.local_ptr(buf,(rr,cc))
    for ri in tl.static_range(0,R):
        row=tl.program_id(0)*R+ri
        s=tl.full((1,B),0.,tl.float32)
        for k in range(0,end,B):
            tle.gpu.copy(desc,buf,[1,B],[row,k])
            s+=tl.load(p).to(tl.float32)
        tl.store(out+row+tl.arange(0,1),tl.sum(s,1))

@triton.jit
def explicit(desc, out, N:tl.constexpr, B:tl.constexpr, R:tl.constexpr, MODE:tl.constexpr):
    buf=tle.gpu.alloc([R,B],dtype=desc.dtype,scope=tle.gpu.lmem)
    r=tl.broadcast_to(tl.arange(0,R)[:,None],(R,B))
    c=tl.broadcast_to(tl.arange(0,B)[None,:],(R,B))
    p=tle.gpu.local_ptr(buf,(r,c))
    tl.store(p,tl.full((R,B),7,tl.float32).to(desc.dtype))
    tle.gpu.copy(desc,buf,[R,B],[0,0])
    tl.store(p,tl.full((R,B),0,tl.float32).to(desc.dtype),mask=c>=N)
    if MODE==1: x=tl.load(p,mask=c<N,other=0.)
    else: x=tl.load(p)
    if MODE==0: x=tl.where(c<N,x,0.)
    if MODE==3: tl.store(out+tl.arange(0,B),tl.sum(x.to(tl.float32),0))
    else: tl.store(out+tl.arange(0,R),tl.sum(x.to(tl.float32),1))

