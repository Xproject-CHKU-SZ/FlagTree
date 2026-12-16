import json,torch,pytest,triton
from pathlib import Path
from repro import add_one
@pytest.mark.parametrize("dtype",[torch.float16,torch.bfloat16,torch.float32])
@pytest.mark.parametrize('width',[16,32,64,128])
@pytest.mark.parametrize('callback',[False,True])
def test_cache_and_bounds(dtype,width,callback):
    n=4*width
    a=torch.full((n+2048,),17,dtype=dtype)
    a[1024:1024+n]=(torch.arange(n)%37).to(dtype)
    x=a.cuda()
    y=torch.full_like(x,-73)
    grids=[lambda m:(4,) for _ in range(4)] if callback else [(4,)]*4
    sizes=[];errs=[];wrong=[]
    for grid in grids:
        y.fill_(-73)
        add_one[grid](x[1024:1024+n],y[1024:1024+n],width,num_warps=4,num_stages=1)
        sizes.append(len(add_one.device_caches[torch.cuda.current_device()][0]))
        b=y.cpu()
        assert torch.equal(x.cpu(),a)
        errs.append(int((b[1024:1024+n]!=(a[1024:1024+n].float()+1).to(dtype)).sum()))
        wrong.append((b[1024+n:]!=-73).nonzero().flatten().tolist())
        assert (b[:1024]==-73).all()
    file=Path('extra.json')
    data=json.loads(file.read_text())if file.exists()else []
    data.append(dict(dtype=str(dtype),width=width,callback=callback,errors=errs,sizes=sizes,guard_indices=wrong))
    file.write_text(json.dumps(data))
    assert not any(errs)
    assert len(set(sizes))==1
    assert not any(wrong)
