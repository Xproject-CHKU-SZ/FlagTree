from kernels import explicit, local_tile
from triton.tools.tensor_descriptor import TensorDescriptor
import pytest,torch
@pytest.mark.parametrize('width',[256,512])
@pytest.mark.parametrize('dtype',[torch.float16,torch.bfloat16])
@pytest.mark.parametrize('mode',[0,2])
def test_warm_writes(width,dtype,mode):
    fn=explicit if mode else local_tile
    x=torch.empty((8,width),device='cuda',dtype=dtype)
    desc=TensorDescriptor.from_tensor(x,[8,width])
    for i in range(20):
        a=(((torch.arange(8*width)*11+i*17)%47)-23).reshape(8,width).to(dtype)
        x.copy_(a)
        y=torch.full((72,),-137.,device='cuda',dtype=torch.float32)
        fn[(1,)](desc,y[32:40],width-5,width,8,mode,num_warps=4,num_stages=1,is_sdnn=False)
        got=y.cpu()
        assert torch.equal(x.cpu(),a) and bool((got[:32]==-137.).all() and (got[40:]==-137.).all())
        assert torch.equal(got[32:40],a[:,:width-5].float().sum(1)),(i,got[32:40].tolist())
