import json,sys,traceback
from pathlib import Path
import torch,triton
import triton.language as tl
import triton.experimental.tle.language as tle
from triton.tools.tensor_descriptor import TensorDescriptor
from triton._C import libtriton
import case_original
@triton.jit
def copy_tail(input_desc, output_desc, START:tl.constexpr, R:tl.constexpr, C:tl.constexpr, DTYPE:tl.constexpr, SYNC:tl.constexpr):
    tile=tle.gpu.alloc([R,C],dtype=DTYPE,scope=tle.gpu.lmem)
    r=tl.broadcast_to(tl.arange(0,R)[:,None],(R,C))
    c=tl.broadcast_to(tl.arange(0,C)[None,:],(R,C))
    ptr=tle.gpu.local_ptr(tile,(r,c))
    tl.store(ptr,tl.full([R,C],-13,DTYPE))
    tle.gpu.copy(input_desc,tile,[R,C],[0,START],sync=SYNC)
    if not SYNC:
        tle.gpu.dma_wait()
    tle.gpu.copy(tile,output_desc,[R,C],[0,0])
def raw(dtype,pad,start,n,rows=64,sync=True):
    r,c=64,128
    x=((torch.arange(r*(256+32)).reshape(r,288)%19)+1).to(dtype)
    source=x.cuda()
    y=torch.full((r,c+32),-31,dtype=dtype).cuda()
    inp=TensorDescriptor.from_tensor(source[:rows,:n],[r,c],padding=pad)
    out=TensorDescriptor.from_tensor(y[:,:c],[r,c])
    kern=copy_tail[(1,)](inp,out,start,r,c,getattr(tl,str(dtype).split('.')[-1]),sync,num_warps=8,num_stages=1,is_sdnn=False)
    got=y.cpu();ref=torch.full_like(got,-31);ref[:,:c].fill_(float('nan') if pad=='nan' else 0)
    valid=max(0,min(c,n-start))
    if valid:ref[:rows,:valid]=x[:rows,start:start+valid]
    equal=(got==ref)|(torch.isnan(got)&torch.isnan(ref)) if dtype.is_floating_point else got==ref
    return dict(n=n,rows=rows,sync=sync,start=start,valid=valid,dtype=str(dtype),padding=pad,bad=int((~equal[:,:c]).sum()),bad_guard=int((~equal[:,c:]).sum()),actual=got[0,:8].float().tolist(),tail=got[0,valid:valid+3].float().tolist(),compiled_hash=kern.hash,examples=[(i,j,float(got[i,j]),float(ref[i,j])) for i,j in ((~equal).nonzero().tolist()[:10])])
if __name__=='__main__':
    torch.manual_seed(61);torch.set_num_threads(1); assert triton.runtime.driver.active.get_current_target().arch==3
    target=Path(sys.argv[1]);result={'native':libtriton.__file__,'device':str(triton.runtime.driver.active.get_current_target()),'original':case_original.probe()};target.write_text(json.dumps(result,indent=2))
    result['tiles']=[]
    for dtype in (torch.float16,torch.bfloat16,torch.float32,torch.int32):
        for start,n in [(0,128),(128,167),(128,128)]:
            for pad in ('zero','nan') if dtype.is_floating_point else ('zero',):
                try:row=raw(dtype,pad,start,n)
                except Exception:row={'error':traceback.format_exc(),'dtype':str(dtype),'padding':pad,'start':start,'n':n}
                result['tiles'].append(row);target.write_text(json.dumps(result,indent=2))
    for pad in ('zero','nan'):
        for rows in (47,64):
            for sync in (True,False):
                try:row=raw(torch.float16,pad,128,167,rows,sync)
                except Exception:row={'error':traceback.format_exc(),'dtype':'float16','padding':pad,'rows':rows,'sync':sync}
                result['tiles'].append(row);target.write_text(json.dumps(result,indent=2))
    print('original:',[(a.get('bad'),a.get('first')) for a in result['original']]);print('tiles:',[(a.get('bad'),a.get('bad_guard')) for a in result['tiles']])
