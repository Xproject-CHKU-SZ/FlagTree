"""P800 regression for M31/M103/M119/M140/M141: tails, holes and loop state."""
import pytest
import torch,triton,triton.language as tl
from torch._inductor.runtime import triton_helpers as th

@triton.jit
def double_norm(X,Y,Z,M:tl.constexpr,N:tl.constexpr,HOLE:tl.constexpr,BX:tl.constexpr,BR:tl.constexpr):
 row=tl.program_id(0)*BX+tl.arange(0,BX)[:,None]
 col=tl.arange(0,BR)[None,:]
 m=tl.full((BX,BR),0,tl.float32);v=tl.full((BX,BR),0,tl.float32);w=tl.full((BX,BR),0,tl.float32)
 for start in range(0,N,BR):
  c=col+start;ok=(row<M)&(c<N)
  if HOLE:ok=ok&(c%7!=2)
  x=tl.load(X+row*N+c,ok,other=0).to(tl.float32)
  mm,vv,ww=th.welford_reduce(x,m,v,w,start==0)
  m=tl.where(ok,mm,m);v=tl.where(ok,vv,v);w=tl.where(ok,ww,w)
 mean,var,count=th.welford(m,v,w,1)
 m2=tl.full((BX,BR),0,tl.float32);v2=tl.full((BX,BR),0,tl.float32);w2=tl.full((BX,BR),0,tl.float32)
 for start in range(0,N,BR):
  c=col+start;ok=(row<M)&(c<N)
  if HOLE:ok=ok&(c%7!=2)
  x=tl.load(X+row*N+c,ok,other=0).to(tl.float32)
  y=(x-mean[:,None])*tl.rsqrt(var[:,None]/count[:,None]+1.e-5)
  y=y*(1.+c.to(tl.float32)*0.001)+0.03
  mm,vv,ww=th.welford_reduce(y,m2,v2,w2,start==0)
  m2=tl.where(ok,mm,m2);v2=tl.where(ok,vv,v2);w2=tl.where(ok,ww,w2)
  tl.store(Y+row*N+c,y,ok)
 mean2,var2,count2=th.welford(m2,v2,w2,1)
 for start in range(0,N,BR):
  c=col+start;ok=(row<M)&(c<N)
  if HOLE:ok=ok&(c%7!=2)
  y=tl.load(Y+row*N+c,ok,other=0)
  z=(y-mean2[:,None])*tl.rsqrt(var2[:,None]/count2[:,None]+1.e-5)
  tl.store(Z+row*N+c,z,ok)

@triton.jit
def norm3d(X,Y,M:tl.constexpr,N:tl.constexpr,S:tl.constexpr,HOLE:tl.constexpr,B:tl.constexpr):
 row=tl.program_id(0)+tl.arange(0,1)[:,None,None]
 head=tl.arange(0,1)[None,:,None]
 col=tl.arange(0,B)[None,None,:]
 ok=(row<M)&(col<N)
 if HOLE:ok=ok&(col%7!=2)
 x=tl.load(X+row*S+head*N+col,ok,other=0).to(tl.float32)
 count=tl.sum(ok.to(tl.float32),2)
 rms=tl.rsqrt(tl.sum(x*x,2)/count+1.e-5)
 y=x*rms[:,:,None]
 tl.store(Y+row*S+head*N+col,y,ok)


def _p800():
    if not torch.cuda.is_available():
        pytest.skip('P800 is required')
    target = triton.runtime.driver.active.get_current_target()
    if target.arch != 3:
        pytest.skip('P800 backend is required')


def test_double_welford(tmp_path, monkeypatch):
    _p800()
    monkeypatch.setenv("BENCH_OUT", str(tmp_path))
    from pathlib import Path
    import os,json,hashlib
    out=Path(os.environ['BENCH_OUT']);results=[];torch.manual_seed(73)
    for m,n,bx,br in [(17,33,16,32),(33,1024,16,32),(3,257,1,1024),(1,8,1,32)]:
     for half in (False,True):
      for hole in (False,True):
       x=torch.randn(m,n,dtype=torch.float16 if half else torch.float32,device='cuda');y=torch.full((m,n),-987.,device='cuda');z=torch.full_like(y,-987.)
       k=double_norm[(triton.cdiv(m,bx),)](x,y,z,m,n,hole,bx,br,num_warps=4);torch.cuda.synchronize()
       a=x.cpu().double();mask=torch.ones(n,dtype=torch.bool)
       if hole:mask[2::7]=False
       ref=a[:,mask];ref=(ref-ref.mean(-1,keepdim=True))*torch.rsqrt(ref.var(-1,unbiased=False,keepdim=True)+1e-5)
       ref=ref*(1.+torch.arange(n).double()[mask]*.001)+.03
       ref2=(ref-ref.mean(-1,keepdim=True))*torch.rsqrt(ref.var(-1,unbiased=False,keepdim=True)+1e-5)
       actual=[y.cpu(),z.cpu()];bad=0;maxerr=0.
       for val,expected in zip(actual,(ref,ref2)):
        delta=(val[:,mask].double()-expected).abs();bad+=int((delta>3e-4+3e-4*expected.abs()).sum());maxerr=max(maxerr,float(delta.max()))
        assert torch.all(val[:,~mask]==-987)
       record=dict(shape=[m,n],tile=[bx,br],half=half,hole=hole,bad=bad,max_abs=maxerr,machine=hashlib.sha256(k.asm['xpubin']).hexdigest())
       results.append(record);(out/'engine-coverage-regression.json').write_text(json.dumps(results,indent=2));assert bad==0,record
    print('PASSED',len(results),'masked double-Welford device cases',flush=True)

def test_rank_three_singleton(tmp_path, monkeypatch):
    _p800()
    monkeypatch.setenv("BENCH_OUT", str(tmp_path))
    from pathlib import Path
    import os,json,hashlib
    out=Path(os.environ['BENCH_OUT']);result=[];torch.manual_seed(83)
    for n in (8,33,129,256):
     for dtype in (torch.float16,torch.float32):
      for hole in (False,True):
       m=7;stride=n+5;x=torch.randn(m,stride,device='cuda',dtype=dtype);y=torch.full((m,stride),-987.,device='cuda')
       k=norm3d[(m,)](x,y,m,n,stride,hole,triton.next_power_of_2(n),num_warps=4);torch.cuda.synchronize()
       mask=torch.arange(stride)<n
       if hole:mask&=torch.arange(stride)%7!=2
       a=x.cpu().double()[:,mask];ref=a*torch.rsqrt((a*a).mean(-1,keepdim=True)+1e-5);actual=y.cpu();delta=(actual[:,mask]-ref).abs()
       row=dict(n=n,dtype=str(dtype),hole=hole,bad=int((delta>3e-4+3e-4*ref.abs()).sum()),max_abs=float(delta.max()),machine=hashlib.sha256(k.asm['xpubin']).hexdigest())
       assert torch.all(actual[:,~mask]==-987);result.append(row);(out/'engine-singleton-regression.json').write_text(json.dumps(result,indent=2));assert row['bad']==0,row
    print('PASSED',len(result),'singleton/rank-three/tail/hole device cases',flush=True)
