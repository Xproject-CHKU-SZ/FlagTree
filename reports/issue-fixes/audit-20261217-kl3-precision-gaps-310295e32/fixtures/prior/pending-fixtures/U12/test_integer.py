import torch, pytest, triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from repro import gm_mask
from triton.backends.xpu.compiler import XPUBackend
@pytest.mark.parametrize("dtype",[torch.int32])
@pytest.mark.parametrize('explicit',[True,False])
@pytest.mark.parametrize("clamp",[True,False])
def test_target(dtype,explicit,clamp):
    target=GPUTarget("cuda",86,32) if explicit else triton.runtime.driver.active.get_current_target()
    assert XPUBackend(target).target.arch==3
    ty="*i"+str(torch.iinfo(dtype).bits)
    src=ASTSource(gm_mask,{"a":ty,"o":"*fp32","N":"constexpr","B":"constexpr","CLAMP":"constexpr"},{"N":33,"B":64,"CLAMP":clamp})
    fn=triton.compile(src,target=target,options={"num_warps":4,"num_stages":1})
    x=(torch.arange(64)%3).to(dtype)
    y=torch.full((129,),-43.,device='cuda')
    fn[1,1,1](x.cuda(),y[64:65])
    b=y.cpu()
    assert b[64]==x[:33].float().sum() and (b[:64]==-43).all() and (b[-64:]==-43).all()
