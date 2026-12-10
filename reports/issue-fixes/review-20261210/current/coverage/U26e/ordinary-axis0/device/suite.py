import sys,hashlib,json,statistics
from pathlib import Path
import torch,triton
from triton._C import libtriton
from triton.compiler.compiler import CompiledKernel
from test_plain_kl3_column_reduction import check_column_reduce
from witness import ordinary_2d
def write(f,d):f.write_text(json.dumps(d,indent=2))
def dig(b):return hashlib.sha256(b).hexdigest()
def summary(k):
    return {'group':{str(i):str(j) for i,j in k.metadata_group.items()},'hash':k.hash,'xpubin':dig(k.asm['xpubin'])}
def witness(work,role):
    records={}
    detail={'cases':records,'role':role,'native':str(Path(libtriton.__file__).resolve())}
    for rows,cols in [(8,128),(8,256),(8,512),(8,1024),(4,1024),(16,256),(16,512)]:
        for dtype in [torch.float32,torch.float16,torch.bfloat16]:
            for use_max in [False,True]:
                for pitched in ([False,True] if (rows,cols)==(8,1024) else [False]):
                    key=f'{rows}x{cols}_'+str(dtype).split('.')[-1]+('_max' if use_max else '_sum')+('_pitched' if pitched else '')
                    try:
                        k,result=check_column_reduce(rows,cols,dtype,pitched,use_max);records[key]={**summary(k),**result}
                    except Exception as exc:records[key]={'error':str(exc)[-1800:]}
                    write(work/(role+'-device.json'),detail)
    # Unmodified original FP32 pointwise and row / column sum reproducer; its
    # shape-dependent compile failure predates the extended test suite.
    bench={}
    for r,c,mode in [(8,128,2),(8,256,2),(8,512,2),(8,1024,2),(8,1024,1),(8,1024,0)]:
        g=1048576//(r*c);key=f'{r}x{c}_'+['pointwise','rows','columns'][mode]
        ix=torch.arange(g*r*c,dtype=torch.int64)
        host=((ix*31+ix//c*17+ix//13)%211-100).float().reshape(g,r,c)
        x=host.cuda();ref=[host*2+3,host.sum(2),host.sum(1)][mode].flatten()
        y=torch.full((len(ref)+64,),-12345.,device='cuda')
        if role!='both':
            try:
                k=ordinary_2d[(g,)](x,y[32:],mode,r,c,is_sdnn=False,num_warps=4,num_stages=1)
                got=y.cpu();bench[key]={**summary(k),'wrong':int((got[32:-32]!=ref).sum()),'guards':int((got[:32]!=-12345).sum()+(got[-32:]!=-12345).sum())}
            except Exception as exc:bench[key]={'error':str(exc)[-1800:]}
    write(work/(role+'-original.json'),bench)
if __name__=='__main__':
    torch.set_num_threads(1);torch.manual_seed(61)
    witness(Path(sys.argv[1]),sys.argv[2])
