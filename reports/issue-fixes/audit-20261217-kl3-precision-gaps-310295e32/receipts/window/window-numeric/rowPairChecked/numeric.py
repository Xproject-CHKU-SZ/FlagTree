"""Interpreter-only contract checks, independent of P800 codegen."""
import json,torch,triton,os,sys
from scripts.log_archive import LogPath as Path
assert os.environ['TRITON_INTERPRET']=='1'
assert os.environ['CUDA_VISIBLE_DEVICES']==os.environ['XPU_VISIBLE_DEVICES']==''
torch.set_num_threads(1)
out=[]
def record(**d):
    out.append(d)
    Path('results.json').write_text(json.dumps(out,indent=2))
def check(y,ref,n,margin=64,sentinel=-8191.):
    actual=y[margin:margin+n].view(ref.shape)
    assert (y[:margin]==sentinel).all() and (y[margin+n:]==sentinel).all()
    torch.testing.assert_close(actual,ref,atol=3e-4,rtol=3e-4)
    return float((actual-ref).abs().max().item())

from test_row_window import _row_softmax
torch.set_num_threads(1)
out=[]
for dtype in (torch.float32,torch.float16,torch.bfloat16):
    for cols,width in ((16,12),(32,28)):
        rows=144
        n=rows*width
        # Protect the entire unoccupied part of the second program.
        guard=128*width
        before=torch.full((n+2*guard,),-73.,dtype=dtype)
        rng=torch.Generator().manual_seed(124)
        raw=torch.randn((rows,width),generator=rng).to(dtype)
        before[guard:guard+n]=raw.flatten()
        y=before.clone()
        _row_softmax[(2,)](y[guard:guard+n].view(rows,width),rows,width,128,cols)
        assert torch.equal(before[:guard],y[:guard])and torch.equal(before[-guard:],y[-guard:])
        got=y[guard:guard+n].view(rows,width)
        assert torch.isfinite(got).all()and (got>=0).all()
        ref=raw.float().softmax(1)
        quant=ref.to(dtype)
        assert got.dtype==dtype
        # Only the public low-precision tensor is observable on this path.
        torch.testing.assert_close(got,quant,atol=max(3e-4,torch.finfo(dtype).eps),rtol=3e-4)
        record(dtype=str(dtype),width=width,cols=cols,guard=guard,finite=True,
               changed=int((y!=before).sum()),ref_rounding_mismatches=int((got!=quant).sum()),
               peak_vs_rounded_cpu_float32=float((got-quant).abs().max()),
               peak_vs_cpu_float32=float((got.float()-ref).abs().max()))
print('interpreted',len(out))
