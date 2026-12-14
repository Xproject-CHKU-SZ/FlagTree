"""Same GM addresses with different predicates/other are not equivalent loads."""
import pytest
import torch
import triton
import triton.language as tl


@triton.jit
def complementary_loads(X, P, Y, N: tl.constexpr, PERIOD: tl.constexpr,
                        BLOCK: tl.constexpr, SAME_MASK: tl.constexpr):
    i=tl.program_id(0)*BLOCK+tl.arange(0,BLOCK)
    valid=i<N
    left=(i%PERIOD)<PERIOD//2
    a=tl.load(X+i,valid&left,other=1.25)
    if SAME_MASK:
        b=tl.load(X+i,valid&left,other=-2.5)
    else:
        b=tl.load(X+i,valid&~left,other=-2.5)
    tl.device_assert(tl.load(P)>0,'independent diagnostic')
    tl.store(Y+i,a+b,valid)


@pytest.mark.parametrize('period',[16,128,384])
@pytest.mark.parametrize('block',[128,512])
@pytest.mark.parametrize('same_mask',[False,True])
def test_masked_dma_cache_domain(tmp_path,monkeypatch,period,block,same_mask):
    if not torch.cuda.is_available() or triton.runtime.driver.active.get_current_target().backend!='xpu':
        pytest.skip('Requires real XPU')
    monkeypatch.setenv('TRITON_CACHE_DIR',str(tmp_path/'triton-cache'))
    n=4093
    x=(torch.arange(n+4096,device='cuda')%113).float()/32
    flag=torch.ones(1,device='cuda')
    output=torch.full_like(x,-777.)
    complementary_loads[(triton.cdiv(n,block)+2,)](x,flag,output,n,period,block,same_mask,
                                                  num_warps=4,num_stages=1,debug=True)
    torch.cuda.synchronize()
    left=torch.arange(n,device='cuda')%period<period//2
    a=torch.where(left,x[:n],1.25)
    b=torch.where(left if same_mask else ~left,x[:n],-2.5)
    torch.testing.assert_close(output[:n],a+b,atol=0,rtol=0)
    assert bool((output[n:]==-777).all()),'Inactive output overwritten'
