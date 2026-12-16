import torch, pytest, triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource

@triton.jit
def _storage_roundtrip(x,o):
    i = tl.program_id(0)*256+tl.arange(0,256)
    v = tl.load(x+i)
    tl.store(o+i,v+1)

@pytest.mark.parametrize("dtype",[torch.float16,torch.bfloat16,torch.float32])

def test_loaded_package(dtype):
    host=(torch.arange(1024)%67-33).to(dtype)
    a=host.cuda()
    b=torch.full((1152,),73,dtype=dtype,device='cuda')
    kernel=_storage_roundtrip[(4,)](a,b[64:-64],num_warps=4,num_stages=1,is_sdnn=False)
    assert kernel.asm['xpubin']
    c=b.cpu()
    assert a.dtype==dtype and torch.equal(a.cpu(),host)
    assert torch.equal(c[64:-64],(host.float()+1).to(dtype))
    assert (c[:64]==73).all() and (c[-64:]==73).all()
