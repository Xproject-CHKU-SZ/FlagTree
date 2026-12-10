import sys,json,traceback
from pathlib import Path
import torch,triton
import triton.language as tl
from triton.tools.tensor_descriptor import TensorDescriptor
from case_original import row_sum
def run(dtype):
    m,n,rows,cols=600,40999,64,1024
    host=(torch.arange(n)%5+1).repeat(m,1)
    host[:,0]=torch.arange(m)%11
    want=host.sum(1).float()
    xd=host.to(dtype).cuda()
    y=torch.full((m,),-999.,device='cuda')
    src=TensorDescriptor.from_tensor(xd,[rows,cols],padding='zero');dst=TensorDescriptor.from_tensor(y,[rows])
    row_sum[(triton.cdiv(m,rows),)](src,dst,n,rows,cols,getattr(tl,str(dtype).split('.')[-1]),0,num_warps=4,num_stages=1)
    torch.cuda.synchronize()
    got=y.cpu()
    return dict(wrong=int((want!=got).sum()),first=got[:4].tolist(),expected=want[:4].tolist())
if __name__=='__main__':
    result={'m':600,'n':40999,'physical_pitch':40999,'dtype':sys.argv[2],'path':'descriptor short DMA, direct LM load; mode=0'}
    try:result.update(run(getattr(torch,sys.argv[2])))
    except Exception:result['error']=traceback.format_exc()
    Path(sys.argv[1]).write_text(json.dumps(result,indent=2));print(str(result)[-280:])
