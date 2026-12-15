"""Launch the imported bitcast TTIR, including both zero signs and non-finites."""
import pytest, torch, triton
from test_xpu_tensor_bitcast import _input
from triton.backends.compiler import GPUTarget
@pytest.mark.parametrize("dtype,ty,it,bits",[("f32",torch.float32,torch.int32,32),("f16",torch.float16,torch.int16,16),("bf16",torch.bfloat16,torch.int16,16)])
@pytest.mark.parametrize("n",[128,1024])
def test_bitcast_bits(tmp_path,dtype,ty,it,bits,n):
    p=tmp_path/'flip.ttir'
    p.write_text(_input(dtype,bits,n,'arith.bitcast'))
    k=triton.compile(str(p),target=GPUTarget('cuda',3,1),options={'is_sdnn':False,'num_warps':8,'num_stages':1})
    raw=(torch.arange(n,dtype=torch.int64)*137001).to(it)
    raw[:8]=torch.tensor([0.,-0.,1.,-1.,float('inf'),-float('inf'),float('nan'),-2.5],dtype=ty).view(it)
    x=raw.view(ty).cuda()
    y=torch.full((n+64,),-7.,device='cuda',dtype=ty)
    k[(1,1,1)](x,y[32:32+n])
    got=y.cpu()
    assert torch.equal(x.cpu().view(it),raw) and (got[:32]==-7).all() and (got[32+n:]==-7).all()
    assert torch.equal(got[32:-32].view(it),raw^(-(1<<(bits-1))))
