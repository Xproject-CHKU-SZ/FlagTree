"""Trace the exact short row kernel. Allocate sentinels behind every view and use full and partial blocks."""
import json
from pathlib import Path
"""KL3 tests for vector rows and independent predicated reads."""
import pytest
import torch
import triton
import triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource


@triton.jit
def _masked_rows(x, flags, out, rows, WIDTH: tl.constexpr, COLS: tl.constexpr, BLOCK: tl.constexpr):
    i = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)[:, None]
    j = tl.arange(0, COLS)[None, :]
    live = (i < rows) & (j < WIDTH)
    v = tl.load(x + i * WIDTH + j, live, 0.).to(tl.float32)
    key = tl.load(flags + i // 13 * WIDTH + j, live, 0)
    scores = v + tl.where(key != 0, 0., -10000.)
    m = tl.max(tl.where(live, scores, -float('inf')), 1)
    num = tl.exp(scores - m[:, None])
    total = tl.sum(tl.where(live, num, 0.), 1)
    tl.store(out + i * COLS + j, num / total[:, None], live)




def test_probe():
    torch.set_num_threads(1)
    results=[]
    for width,block,rows in [(15,128,389),(15,128,384),(16,128,389),(15,64,389),(17,128,389),(15,256,389)]:
        cols=triton.next_power_of_2(width)
        dtype=torch.float32
        x=((torch.arange(rows*width)%29-14)/8.).reshape(rows,width).to(dtype)
        flags=torch.arange(triton.cdiv(rows,13)*width).reshape(-1,width)%3
        X=torch.cat((x,torch.zeros((block,width)))).cuda()
        F=torch.cat((flags,torch.zeros((block,width),dtype=torch.long))).cuda()
        output=torch.full((rows+block,cols),-7.,device='cuda',dtype=dtype)
        k=_masked_rows[(triton.cdiv(rows,block),)](X[:rows], F[:flags.shape[0]], output[:rows],rows,width,cols,block)
        a=output.cpu()
        valid=flags[torch.arange(rows)//13]!=0
        ref=torch.softmax(x.double()+torch.where(valid,0.,-10000.),-1).float()
        got=a[:rows,:width]
        bad=~torch.isclose(got,ref,atol=1e-6,rtol=1e-6)
        alt=~torch.isclose(got,ref,atol=.0003,rtol=.0003)
        fail=bad.any(-1)
        res=dict(width=width,block=block,rows=rows,bad=int(bad.sum()),over=int(alt.sum()),changed_pad=int((a[:rows,width:]!=-7).sum()),tail=int((a[rows:]!=-7).sum()),unwritten=int((got==-7).sum()),failed_rows=int(fail.sum()),start=fail.nonzero().flatten()[:22].tolist(),badcols=bad.sum(0).tolist(),first=a[:4].tolist(),last=a[rows-5:rows+2].tolist(),goal=ref[:4].tolist(),asm=list(k.asm))
        if width==15 and block==128:
            for label in k.asm:
                if label in ['ttxir','ttir','ttgir','llir','ttxpuir']:
                    res[label]=str(k.asm[label])
        results.append(res)
        Path('extra.json').write_text(json.dumps(results,indent=1))
