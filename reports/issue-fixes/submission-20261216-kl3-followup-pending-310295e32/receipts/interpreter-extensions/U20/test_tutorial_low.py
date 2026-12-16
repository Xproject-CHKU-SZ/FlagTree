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
    X,W,B=x.clone(),w.clone(),b.clone()
    eager=torch.nn.functional.layer_norm(X.float(),(n,),W.float(),B.float(),.001).cpu()
    u=x.double()
    avg=u.mean(1)
    inv=((u-avg[:,None]).square().mean(1)+.001).rsqrt()
    ref=((u-avg[:,None])*inv[:,None]*w.double()+b.double()).float()
    vals=[]
    for ot in [torch.float32,dt]:
        out=torch.full((m*n+128,),-73.,dtype=ot,device='cpu')
        mean=torch.full((m+128,),-73.,device='cpu')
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
    torch.testing.assert_close(pre,eager,atol=.003,rtol=.003)
