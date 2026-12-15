"""Numerical and red-zone check of both mode 3 cases from the original SDNN contract suite."""
import torch,pytest
from test_xpu_sdnn_rows import _shared_row
@pytest.mark.parametrize("rows",[1,16])
def test_shared_bf16_mode3(rows):
    h=((torch.arange(rows*256).reshape(rows,256)%13)-6).to(torch.bfloat16)
    x=h.cuda()
    out=torch.full((rows+64,),-137.,dtype=torch.float32,device='cuda')
    obj=_shared_row[(1,)](x,out[32:-32],rows,1,is_sdnn=True,num_warps=8,num_stages=1)
    assert obj.metadata.is_sdnn and obj.asm['xpubin']
    expected=(h.float()+(h*h).float()).sum(1)
    assert torch.equal(x.cpu(),h)
    got=out.cpu()
    assert (got[:32]==-137.).all() and (got[-32:]==-137.).all()
    assert torch.equal(got[32:-32],expected),(got[32:-32].tolist(),expected.tolist())
