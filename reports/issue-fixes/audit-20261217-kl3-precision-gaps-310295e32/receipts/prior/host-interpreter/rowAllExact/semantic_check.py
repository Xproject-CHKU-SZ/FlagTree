"""Interpreter-only contract checks, independent of P800 codegen."""
import json,torch,triton,os,sys
from scripts.log_archive import LogPath as Path
assert os.environ['TRITON_INTERPRET']=='1'
assert os.environ['CUDA_VISIBLE_DEVICES']==os.environ['XPU_VISIBLE_DEVICES']==''
torch.set_num_threads(1)
out=[]
def record(**d):
    out.append(d)
    Path('results.json').write_text(json.dumps(out,indent=2))
def check(y,ref,n,margin=64,sentinel=-8191.):
    actual=y[margin:margin+n].view(ref.shape)
    assert (y[:margin]==sentinel).all() and (y[margin+n:]==sentinel).all()
    torch.testing.assert_close(actual,ref,atol=3e-4,rtol=3e-4)
    return float((actual-ref).abs().max().item())
if sys.argv[1]=='M124':
    from test_pitched_row_softmax import _window_bias
    for dt in [torch.float16,torch.bfloat16,torch.float32]:
        for pitch in [12,16,29,8192]:
            n,w=144,12
            gen=torch.Generator().manual_seed(42)
            x=torch.randn(n,w,generator=gen).to(dt)
            b=torch.full((256,pitch),13.)
            b[:n,:w]=torch.randn(n,w,generator=gen)
            b=b.to(dt)
            xx=x.clone();bb=b.clone()
            ref=(x.float()+b[:n,:w].float()).softmax(1)
            y=torch.full((n*w+128,),-8191.)
            _window_bias[(2,)](x,b,y[64:-64].view(n,w),w,pitch,n,16)
            peak=check(y,ref,n*w);assert torch.equal(x,xx)and torch.equal(b,bb)
            record(dtype=str(dt),pitch=pitch,peak=peak,guard=True,unchanged=True)
elif sys.argv[1]=='U20':
    from tutorial import _layer_norm_fwd_fused
    for dt in [torch.float16,torch.bfloat16,torch.float32]:
        for affine in [True,False]:
            m,n=16,1024
            gen=torch.Generator().manual_seed(61)
            x=(1000+torch.randn(m,n,generator=gen)*.1+torch.randn(n,generator=gen)).to(dt)
            w=(torch.randn(n,generator=gen)*.1 if affine else torch.ones(n)).to(dt)
            b=(torch.randn(n,generator=gen)*.1 if affine else torch.zeros(n)).to(dt)
            y=torch.full((m*n+128,),-8191.)
            mean=torch.empty(m);rs=torch.empty(m)
            _layer_norm_fwd_fused[(m,)](x,y[64:-64].view(m,n),w,b,mean,rs,n,n,.001,BLOCK_SIZE=n)
            u=x.double();avg=u.mean(1);inv=((u-avg[:,None]).square().mean(1)+.001).rsqrt()
            ref=((u-avg[:,None])*inv[:,None]*w.double()+b.double()).float()
            peak=check(y,ref,m*n)
            torch.testing.assert_close(mean,avg.float(),atol=1e-4,rtol=0)
            torch.testing.assert_close(rs,inv.float(),atol=3e-4,rtol=3e-4)
            record(dtype=str(dt),affine=affine,peak=peak,guard=True)
elif sys.argv[1]=='D03':
    from repro import add_one
    for dt in [torch.float16,torch.bfloat16,torch.float32]:
        for width in [16,32,64,128]:
            n=4*width
            a=torch.full((n+2048,),17,dtype=dt);a[1024:-1024]=(torch.arange(n)%37).to(dt)
            orig=a.clone()
            for grid in [(4,),lambda m:(4,)]:
                y=torch.full_like(a,-73)
                add_one[grid](a[1024:-1024],y[1024:-1024],width)
                assert torch.equal(y[1024:-1024],orig[1024:-1024]+1)
                assert torch.equal(orig,a) and (y[:1024]==-73).all()and(y[-1024:]==-73).all()
                record(dtype=str(dt),width=width,callback=callable(grid),guard=True,peak=0)
print('CPU interpreter',len(out))
