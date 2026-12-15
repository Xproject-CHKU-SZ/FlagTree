"""Separate LM row reduction, predicate count, initial sentinel and DMA placement."""
from kernels import local_tile
import torch, triton, pytest, hashlib, json
from triton.tools.tensor_descriptor import TensorDescriptor
obs=[]
@pytest.mark.parametrize("dt",[torch.float16,torch.bfloat16])
@pytest.mark.parametrize("width",[256,512])
@pytest.mark.parametrize("pattern",["uniform7","ones","count","rowtag","full"])
def test_rows(dt,width,pattern):
    r=torch.arange(8).reshape(8,1)
    h=torch.arange(8*width).reshape(8,width)%23+1
    if pattern in ('ones','count'):h.fill_(1)
    if pattern=='uniform7':h.fill_(7)
    if pattern=='rowtag':h[:]=r+1
    h=h.to(dt)
    x=h.cuda()
    buf=torch.full((72,),-137.,device='cuda',dtype=torch.float32)
    n=width-5 if pattern=='count' else width
    mode=0 if pattern=='count' else 4
    b=local_tile[(1,)](TensorDescriptor.from_tensor(x,[8,width]),buf[32:40],n,width,8,mode,num_stages=1,num_warps=4,is_sdnn=False)
    got=buf.cpu()
    ref=h[:,:n].float().sum(1)
    ok=bool(torch.equal(x.cpu(),h) and (got[:32]==-137.).all() and (got[40:]==-137.).all())
    obs.append(dict(pattern=pattern,dtype=str(dt),width=width,guards=ok,actual=got[32:40].tolist(),expected=ref.tolist(),binary=hashlib.sha256(b.asm['xpubin']).hexdigest()))
    with open('extra.json','w') as f:json.dump(obs,f)
    assert ok and torch.equal(got[32:40],ref)
