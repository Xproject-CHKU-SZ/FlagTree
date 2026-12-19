"""Per-case observer for unmodified public pytest calls. The tests still perform their original assertions."""
import sys, hashlib, json, os
import pytest
import torch
from triton.runtime.jit import JITFunction

def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()

def native():
    x=torch.arange(64,device='cuda',dtype=torch.float32).reshape(8,8)
    y=(x@torch.eye(8,device='cuda')+1).cpu()
    torch.cuda.synchronize()
    assert torch.equal(y,torch.arange(64).reshape(8,8)+1)
    return int(y.sum())

def delta(a,b,tol):
    a=a.double()
    b=b.double()
    assert a.shape==b.shape
    bad_special=~((torch.isfinite(a)&torch.isfinite(b)) | (a==b) | (torch.isnan(a)&torch.isnan(b)))
    good=torch.isfinite(b)&torch.isfinite(a)
    diff=(a[good]-b[good]).abs()
    return dict(max_abs=float(diff.max()),over=int((diff>tol+tol*b[good].abs()).sum()),
        special_mismatch=int(bad_special.sum()),count=b.numel(),nonfinite=int((~torch.isfinite(a)).sum()),tol=tol)

def observe(v):
    x=v['x']
    if 'den' in v:
        xx,mm,num,den,n,block,rblock=v['args']
        assert xx.is_cuda and mm.is_cuda and num.is_cuda and den.is_cuda
        m=v['m']
        a,b=v['a'],v['b']
        assert a.dtype==b.dtype==torch.float32 and m.dtype==torch.int64
        assert x.shape==(16,n,384) and a.shape==b.shape==(16,384)
        assert torch.equal(xx.cpu(),x) and torch.equal(mm.cpu(),m)
        assert all(y.numel()==10240 and bool((y[6144:].cpu()==-797.).all()) for y in [num,den])
        ref=v['ref'];count=v['count']
        assert ref.dtype==torch.float64
        w=mm.float()
        eager=(xx.float()*w.unsqueeze(-1)).sum(1).cpu()
        count_eager=w.sum(1,keepdim=True).cpu().expand_as(b)
        return dict(op='pool',dtype=str(x.dtype),n=n,block=block,rblock=rblock,mask=str(m.dtype),
            candidate_vs_cpu=delta(a,ref,.0003),candidate_vs_eager=delta(a,eager,.0003),
            eager_vs_cpu=delta(eager,ref,.0003),count_wrong_cpu=int((b!=count).sum()),
            count_wrong_eager=int((b!=count_eager).sum()),count_elements=b.numel(),guard_elements=8192,
            hashes={k:digest(t) for k,t in dict(x=x,m=m,a=a,b=b,cpu=ref,eager=eager,count=count).items()})
    xx=v['xx'];out=v['out'];expected=v['expected'];z=v['z']
    assert xx.is_cuda and v['y'].is_cuda and out.dtype==x.dtype==torch.float16 and x.numel()==65536
    assert torch.equal(xx.cpu().view(torch.int16),x.view(torch.int16))
    assert (z[:64]==-73).all() and (z[-64:]==-73).all()
    cpu=x.double().tanh();eager=xx.float().tanh().cpu()
    rounded=cpu.half()
    samebits=(out.view(torch.int16)==rounded.view(torch.int16)) | (out.isnan()&rounded.isnan())
    return dict(op='tanh',dtype=str(x.dtype),block=256,guard_elements=128,
        candidate_vs_cpu=delta(out,cpu,.003),candidate_vs_eager=delta(out,eager,.003),
        cpu32=delta(out,expected,.003),eager_vs_cpu=delta(eager,cpu,.0003),
        vs_rounded_fp64_bit_differences=int((~samebits).sum()),
        beyond_half_eps=int((~torch.isclose(out.float(),rounded.float(),atol=0,rtol=torch.finfo(x.dtype).eps,equal_nan=True)).sum()),
        tiny_wrong=int(((out.view(torch.int16)!=x.view(torch.int16))&(x.float().abs()<=2.**-12)).sum()),
        signed_zero_wrong=int((out[x==0].signbit()!=x[x==0].signbit()).sum()),
        saturated_wrong=int((out[x.abs()>=16]!=x[x.abs()>=16].sign()).sum()),
        hashes={k:digest(t) for k,t in dict(x=x,out=out,cpu=cpu,eager=eager).items()})

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    before=native()
    print('CASE_START',item.nodeid,flush=True)
    calls=[];variables={}
    test=item.obj.__code__
    jit=JITFunction.run.__code__
    def observe_return(frame,event,result):
        if event!='return':return
        if frame.f_code is test:variables.update(frame.f_locals)
        if frame.f_code is jit and result is not None:
            m=frame.f_locals
            calls.append(dict(warmup=bool(m['warmup']),binary=hashlib.sha256(result.asm['xpubin']).hexdigest(),
                              grid=[int(x) for x in m['grid']],function=m['self'].__name__))
    previous=sys.getprofile()
    try:
        sys.setprofile(observe_return)
        status=yield
    finally:
        sys.setprofile(previous)
    if status.excinfo is not None:return
    torch.cuda.synchronize()
    active=[q for q in calls if not q['warmup']]
    assert len(active)==1 and all(q['binary']==active[0]['binary']for q in calls),calls
    t=observe(variables)
    t.update(name=item.nodeid,before=before,after=native(),calls=calls,active=active[0],guard_wrong=0,input_changed=0)
    print('CASE_DONE',json.dumps(t),flush=True)
    old=json.load(open('extra.json')) if os.path.exists('extra.json') else []
    with open('extra.json','w') as f:json.dump(old+[t],f)
