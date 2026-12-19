"""Original U20 operands. No candidate code, no test hooks, no SDK or input modifications."""
import hashlib, json, torch, os
torch.set_num_threads(1)
assert torch.cuda.device_count()==1
def sign(t):
    return hashlib.sha256(t.cpu().contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()
def health():
    a=torch.arange(64,device='cuda',dtype=torch.float32).reshape(8,8)
    out=(a @ torch.eye(8, device='cuda')+1).cpu()
    torch.cuda.synchronize()
    assert torch.equal(out,torch.arange(64).reshape(8,8)+1)
    return float(out.sum())
def stats(a,b,tol):
    err=(a.double()-b.double()).abs()
    assert torch.isfinite(err).all()
    return dict(peak=float(err.max()),over=int((err>tol+tol*b.double().abs()).sum()),count=err.numel(),tol=tol)
rec=dict(before=health(),cases=[])
for affine in (False,True):
 for dt in (torch.float16,torch.bfloat16):
    m,n=16,1024
    gen=torch.Generator().manual_seed(61)
    x=(1000+torch.randn(m,n,generator=gen)*.1+torch.randn(n,generator=gen)).to(dt)
    w=(torch.randn(n,generator=gen)*.1 if affine else torch.ones(n)).to(dt)
    b=(torch.randn(n,generator=gen)*.1 if affine else torch.zeros(n)).to(dt)
    X,W,B=x.cuda(),w.cuda(),b.cuda()
    eager=torch.nn.functional.layer_norm(X.float(),(n,),W.float(),B.float(),.001).cpu()
    native,mean,s=torch.native_layer_norm(X.float(),(n,),W.float(),B.float(),.001)
    assert torch.equal(native.cpu(),eager)
    for raw,t in ((x,X),(w,W),(b,B)):assert torch.equal(t.cpu(),raw)
    u=x.double()
    avg=u.mean(1)
    inv=((u-avg[:,None]).square().mean(1)+.001).rsqrt()
    ref=((u-avg[:,None])*inv[:,None]*w.double()+b.double()).float()
    rec['cases'].append(dict(dtype=str(dt),affine=affine,hashes={k:sign(v) for k,v in dict(x=x,w=w,b=b,eager=eager,mean=mean,rstd=s,ref=ref).items()},
        y=stats(eager,ref,.0003),mean=stats(mean.view(m).cpu(),avg,.0003),rstd=stats(s.view(m).cpu(),inv,.0003),
        mean_values=mean.view(m).cpu().tolist(),inv_values=s.view(m).cpu().tolist()))
rec['after']=health()
assert rec['before']==rec['after']==2080
print('EAGER_ONLY '+json.dumps(rec),flush=True)
