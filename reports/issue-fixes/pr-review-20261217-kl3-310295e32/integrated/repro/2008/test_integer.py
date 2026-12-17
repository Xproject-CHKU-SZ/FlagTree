import torch, pytest, triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
@triton.jit
def kernel_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx(x,y):
    i=tl.arange(0,128)
    tl.store(y+i,tl.load(x+i)+1)

@triton.jit
def kernel_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx(x,y):
    i=tl.arange(0,128)
    tl.store(y+i,tl.load(x+i)+1)

@pytest.mark.parametrize("dtype",[torch.int8,torch.int16,torch.int32,torch.int64])
@pytest.mark.parametrize('size',[221,280])
def test_entry_names(dtype,size):
    fn=globals()['kernel_'+'x'*size]
    ty="*i"+str(torch.iinfo(dtype).bits)
    kernel=triton.compile(ASTSource(fn,{"x":ty,"y":ty}),target=GPUTarget("cuda",3,1),options={"num_warps":4})
    assert kernel.asm['xpubin']
    x=(torch.arange(128)%37).to(dtype)
    y=torch.full((256,),-79,dtype=dtype,device='cuda')
    kernel[(1,1,1)](x.cuda(),y[64:-64])
    b=y.cpu()
    assert torch.equal(b[64:-64],(x.float()+1).to(dtype))
    assert (b[:64]==-79).all() and (b[-64:]==-79).all()
