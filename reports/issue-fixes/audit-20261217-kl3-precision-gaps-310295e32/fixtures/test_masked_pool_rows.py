"""Diagnostic variant matching the rank-2 mask and two 2D outputs. Not the original captured model kernel."""
import pytest
import torch
import triton
import triton.language as tl
@triton.jit
def _pool2(x, mask, num, den, N:tl.constexpr, R:tl.constexpr, X:tl.constexpr, OUTMASK:tl.constexpr):
    idx=tl.program_id(0)*X+tl.arange(0,X)[:,None]
    j=tl.arange(0,R)[None,:]
    live=(j<N)&(idx<6144)
    v=tl.load(x+idx%384+384*j+384*N*(idx//384),live,eviction_policy='evict_first',other=0.)
    m=tl.load(mask+j+N*(idx//384),live,eviction_policy='evict_last',other=0).to(tl.float32)
    n=tl.sum(tl.where(live,v*m,0.),1)[:,None]
    d=tl.sum(tl.where(live,m,0.),1)[:,None]
    if OUTMASK:
        tl.store(num+idx,n,idx<6144)
        tl.store(den+idx,d,idx<6144)
    else:
        tl.store(num+idx,n)
        tl.store(den+idx,d)

@pytest.mark.parametrize("dtype", [torch.float32, torch.float16, torch.bfloat16])
@pytest.mark.parametrize("n", [13,16,18])
@pytest.mark.parametrize("block", [32,128])
@pytest.mark.parametrize("outmask",[True,False])
def test_masked_pool_rows(dtype,n,block,outmask):
    # Adjacent lanes within a 384-channel vector must read the same physical mask row.
    if triton.runtime.driver.active.get_current_target().arch != 3:
        pytest.skip("requires KL3")
    ar = torch.arange(16*n*384).view(16,n,384)
    host = (ar%19+1).to(dtype)
    lengths = 1 + (torch.arange(16)*5)%(n-1)
    mask = (torch.arange(n)[None,:] < lengths[:,None]).long()
    source = torch.cat([host,torch.full_like(host[:1],-11)]).cuda()
    for sentinel in [0,7]:
        padded = torch.cat([mask,torch.full_like(mask[:1],sentinel)])
        gpu=padded.cuda()
        top = torch.full((6144+512,),-173.,device='cuda')
        bottom = top.clone()
        _pool2[(6144//block,)](source[:16],gpu[:16],top[256:-256],bottom[256:-256],
                               n,triton.next_power_of_2(n),block,outmask,
                               num_warps=8,num_stages=1,is_sdnn=False)
        assert torch.equal(gpu.cpu(),padded)
        assert torch.equal(source.cpu()[:16],host) and (source.cpu()[16]==-11).all()
        expected=(host.float()*mask[:,:,None]).sum(1)
        for buf, ref in [(top,expected),(bottom,lengths[:,None].expand_as(expected).float())]:
            got=buf.cpu()
            assert torch.equal(got[256:-256].view_as(ref),ref)
            assert (got[:256]==-173.).all() and (got[-256:]==-173.).all()
