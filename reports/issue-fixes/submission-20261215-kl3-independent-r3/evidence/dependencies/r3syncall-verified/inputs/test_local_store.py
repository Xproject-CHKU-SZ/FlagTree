"""KL3 TLE masked LM store versus a predicate applied after load."""
import torch
import triton
import pytest
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton.tools.tensor_descriptor import TensorDescriptor
from kernels import local_tile,explicit

@pytest.mark.parametrize('kind', ['fp16','bf16'])
@pytest.mark.parametrize('width',[128,256,512])
@pytest.mark.parametrize('mode',[0,2],ids=['select','store'])
def test_binary(kind,width,mode):
    fn = explicit if mode else local_tile
    args = {'desc': f'tensordesc<{kind}[8,{width}]>', 'out':'*fp32'}
    src = ASTSource(fn, args, constexprs=dict(N=width-5,B=width,R=8,MODE=mode),
                    attrs={(1,):[('tt.divisibility',16)]})
    result = triton.compile(src, target=GPUTarget('cuda',3,1),
                            options=dict(num_stages=1,num_warps=4,is_sdnn=False))
    assert result.asm['xpubin']

@pytest.mark.parametrize('dtype',[torch.float16,torch.bfloat16])
@pytest.mark.parametrize('width',[128,256,512])
@pytest.mark.parametrize('mode',[0,2],ids=['select','store'])
def test_device(dtype,width,mode):
    assert triton.runtime.driver.active.get_current_target().arch == 3
    h = (torch.arange(8*width).reshape(8,width) % 23 + 1).to(dtype)
    # Make every masked-out lane nonzero, independent of descriptor padding.
    x = h.contiguous().cuda()
    y = torch.full((16,),-137.,device='cuda',dtype=torch.float32)
    inp = TensorDescriptor.from_tensor(x,[8,width])
    fn = explicit if mode else local_tile
    fn[(1,)](inp,y[4:12],width-5,width,8,mode,num_stages=1,num_warps=4,is_sdnn=False)
    expected = torch.full((16,),-137.,dtype=torch.float32)
    expected[4:12]=h[:,:width-5].float().sum(1)
    torch.testing.assert_close(y.cpu(),expected,rtol=0,atol=0)
    assert torch.equal(x.cpu(),h)
