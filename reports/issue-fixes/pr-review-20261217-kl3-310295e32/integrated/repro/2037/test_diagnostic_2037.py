import torch,pytest
from tutorial import _layer_norm_fwd_fused

@pytest.mark.parametrize("dt",[torch.float16,torch.bfloat16])
@pytest.mark.parametrize("affine",[False,True])
def test_low(dt,affine):
    m,n=16,1024
    gen=torch.Generator().manual_seed(61)
    x=(1000+torch.randn(m,n,generator=gen)*.1+torch.randn(n,generator=gen)).to(dt)
    w=(torch.randn(n,generator=gen)*.1 if affine else torch.ones(n)).to(dt)
    b=(torch.randn(n,generator=gen)*.1 if affine else torch.zeros(n)).to(dt)
    X,W,B=x.cuda(),w.cuda(),b.cuda()
    eager=torch.nn.functional.layer_norm(X.float(),(n,),W.float(),B.float(),.001).cpu()
    u=x.double()
    avg=u.mean(1)
    inv=((u-avg[:,None]).square().mean(1)+.001).rsqrt()
    ref=((u-avg[:,None])*inv[:,None]*w.double()+b.double()).float()
    vals=[]
    for ot in [torch.float32,dt]:
        out=torch.full((m*n+128,),-73.,dtype=ot,device='cuda')
        mean=torch.full((m+128,),-73.,device='cuda')
        rs=mean.clone()
        _layer_norm_fwd_fused[(m,)](X,out[64:-64].view(m,n),W,B,mean[64:-64],rs[64:-64],n,n,.001,BLOCK_SIZE=n)
        for buf in [out,mean,rs]:
            host=buf.cpu()
            assert (host[:64]==-73).all() and (host[-64:]==-73).all()
        torch.testing.assert_close(mean.cpu()[64:-64],avg.float(),atol=1e-4,rtol=0)
        torch.testing.assert_close(rs.cpu()[64:-64],inv.float(),atol=3e-4,rtol=3e-4)
        vals.append(out.cpu()[64:-64].view(m,n))
    for host,dev in [(x,X),(w,W),(b,B)]:
        assert torch.equal(dev.cpu(),host)
    pre,final=vals
    assert torch.equal(pre.to(dt).view(torch.int16),final.view(torch.int16))
    torch.testing.assert_close(pre,ref,atol=.0003,rtol=.0003)
    import json,os,hashlib
    nf,mu,iv=torch.native_layer_norm(X.float(),(n,),W.float(),B.float(),.001)
    mu=mu.cpu().view(m)
    iv=iv.cpu().view(m)
    mn=mean.cpu()[64:-64]
    ri=rs.cpu()[64:-64]
    def stats(a,r,t=.0003):
        delta=(a.double()-r.double()).abs()
        return dict(abs_max=float(delta.max()),over=int((delta>t+t*r.double().abs()).sum()),count=delta.numel(),nonfinite=int((~a.isfinite()).sum()),tol=t)
    def sign(a):return hashlib.sha256(a.contiguous().view(torch.uint8).numpy().tobytes()).hexdigest()
    eg_reconstruction=(x.float()-mu[:,None])*iv[:,None]*w.float()+b.float()
    swap1=(x.float()-mn[:,None])*iv[:,None]*w.float()+b.float()
    swap2=(x.float()-mu[:,None])*ri[:,None]*w.float()+b.float()
    ar=x.float()
    centered=X.float()-X.float()[:,:1]
    central=torch.nn.functional.layer_norm(centered,(n,),W.float(),B.float(),.001).cpu()
    direct=(((X.float()*X.float()).mean(1)-X.float().mean(1).square())+.001).rsqrt().cpu()
    tol=.003 if dt==torch.float16 else .0003
    rec=dict(dtype=str(dt),affine=affine,tensor_hashes={k:sign(v)for k,v in dict(x=x,w=w,b=b,pre=pre,final=final,eager=eager,ref=ref).items()},
             compiled_vs_reference=stats(pre,ref),compiled_vs_eager=stats(pre,eager,.003),
             compiled_vs_eager_by_dtype=stats(pre,eager,tol),native_vs_functional=stats(nf.cpu(),eager,0),
             eager_vs_reference=stats(eager,ref),eager_mean=stats(mu,avg,0),compiled_mean=stats(mn,avg,0),
             eager_inv=stats(iv,inv),compiled_inv=stats(ri,inv),
             eager_reconstructed=stats(eg_reconstruction,eager),compiled_mean_eager_inv_vs_ref=stats(swap1,ref),
             eager_mean_compiled_inv_vs_ref=stats(swap2,ref),centered_eager_vs_ref=stats(central,ref),
             direct_vs_eager_inv=stats(direct,iv),row_stats=[dict(cpu_mean=float(avg[t]),eager_mean=float(mu[t]),
             compiled_mean=float(mn[t]),cpu_inv=float(inv[t]),eager_inv=float(iv[t]),compiled_inv=float(ri[t])) for t in range(m)])
    past=json.load(open('extra.json')) if os.path.exists('extra.json') else []
    with open('extra.json','w') as f:json.dump(past+[rec],f)
    torch.testing.assert_close(pre,eager,atol=.003,rtol=.003)
