import torch, pytest, triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
@triton.jit
def denom(a,o,N:tl.constexpr,R:tl.constexpr,C:tl.constexpr):
    r=tl.program_id(0)*R+tl.arange(0,R);c=tl.arange(0,C)
    m=tl.full([R,1],-3.4e38,tl.float32);s=tl.zeros([R,1],tl.float32)
    for off in range(0,N,C):
        x=tl.load(a+r[:,None]*N+off+c[None,:]).to(tl.float32)
        mx=tl.maximum(m,tl.max(x,1,keep_dims=True))
        s=s*tl.exp(m-mx)+tl.sum(tl.exp(x-mx),1,keep_dims=True)
        m=mx
    tl.store(o+r[:,None]*C+c[None,:],tl.broadcast_to(s,(R,C)))


@pytest.mark.parametrize("dtype",[torch.float16,torch.bfloat16])

def test_row_index(dtype):
    cpu=torch.randn(512,1024,generator=torch.Generator().manual_seed(61)).to(dtype)
    x=cpu.cuda()
    a=x.float()
    ref=(a-a.amax(1,keepdim=True)).exp().sum(1).cpu()[:,None].expand(-1,128)
    y=torch.full((514,128),-93.,device='cuda')
    denom[(64,)](x,y[1:-1],1024,8,128,num_warps=8,num_stages=1)
    b=y.cpu()
    assert (b[[0,-1]]==-93).all() and torch.equal(x.cpu(),cpu)
    torch.testing.assert_close(b[1:-1],ref,atol=.0003,rtol=.0003)
