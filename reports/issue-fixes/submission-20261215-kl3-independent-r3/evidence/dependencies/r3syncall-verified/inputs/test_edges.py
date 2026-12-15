"""Check additional predicate boundaries, preserving 32 guards on each side."""
from test_local_store import local_tile,explicit,TensorDescriptor
import torch,pytest
@pytest.mark.parametrize('dtype',[torch.float16,torch.bfloat16])
@pytest.mark.parametrize('width',[128,256,512])
@pytest.mark.parametrize('tail',[1,13])
@pytest.mark.parametrize('mode',[0,2],ids=['select','store'])
def test_extra_tail(dtype,width,tail,mode):
    h=((torch.arange(8*width).reshape(8,width)*19+3)%31-15).to(dtype)
    x=h.contiguous().cuda()
    buf=torch.full((72,),-137.,device='cuda',dtype=torch.float32)
    f=explicit if mode else local_tile
    b=f[(1,)](TensorDescriptor.from_tensor(x,[8,width]),buf[32:40],width-tail,width,8,mode,num_stages=1,num_warps=4,is_sdnn=False)
    assert b.asm['xpubin']
    got=buf.cpu()
    assert torch.equal(h,x.cpu()) and bool((got[:32]==-137.).all() and (got[40:]==-137.).all())
    assert torch.equal(got[32:40],h[:,:-tail].float().sum(1))
