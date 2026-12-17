from loc17 import *
from more_checks import local,meta
import more_checks as mc
from concurrent.futures import ThreadPoolExecutor
mc.T=A
fixture='''"""Diagnostic variant matching the rank-2 mask and two 2D outputs. Not the original captured model kernel."""
import triton
import triton.language as tl
@triton.jit
def _pool2(x, mask, num, den, N:tl.constexpr, R:tl.constexpr, X:tl.constexpr, OUTMASK:tl.constexpr):
    idx=tl.program_id(0)*X+tl.arange(0,X)[:,None]
    j=tl.arange(0,R)[None,:]
    live=(j<N)&(idx<6144)
    v=tl.load(x+idx%384+384*j+384*N*(idx//384),live,eviction_policy='evict_first',other=0.)
    m=tl.load(mask+j+N*(idx//384),live,eviction_policy='evict_last',other=0).to(tl.float32)
    n=tl.sum(tl.where(live,v*m,0.),1)[:,None]
    d=tl.sum(tl.where(live,m,0.),1)[:,None]
    if OUTMASK:
        tl.store(num+idx,n,idx<6144)
        tl.store(den+idx,d,idx<6144)
    else:
        tl.store(num+idx,n)
        tl.store(den+idx,d)
'''
compile2='''import json,hashlib,os,re,traceback
from scripts.log_archive import LogPath as Path
from probe import _pool2,triton
import triton._C.libtriton as lib
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton.backends import llvm19_toolchain
assert os.path.samefile(lib.__file__,os.environ["TRITON_LIB"])
assert os.environ["XPU_VISIBLE_DEVICES"]==os.environ["CUDA_VISIBLE_DEVICES"]==""
old=llvm19_toolchain.llir_to_asm
def record(*args,**kw):
    (d/'kernel.ll').write_text(args[0])
    asm=old(*args,**kw)
    (d/'target.s').write_bytes(asm.encode()if isinstance(asm,str)else asm)
    return asm
llvm19_toolchain.llir_to_asm=record
res=[]
for n,b,mask,typ in json.loads(Path('plan.json').read_bytes()):
    d=Path(f'{n}-{b}-{int(mask)}-{typ}');d.mkdir()
    os.environ['TRITON_REPRODUCER_PATH']=str((d/'case.mlir').resolve())
    r={'width':n,'block':b,'mask':mask,'dtype':typ}
    try:
        sig=dict(x='*'+typ,mask='*i64',num='*fp32',den='*fp32')
        opt=dict(num_warps=8,num_stages=1,grid=(6144//b,),is_sdnn=False)
        src=ASTSource(_pool2,sig,constexprs=dict(N=n,R=1<<(n-1).bit_length(),X=b,OUTMASK=mask),attrs={(i,):[('tt.divisibility',16)]for i in range(4)})
        obj=triton.compile(src,target=GPUTarget('cuda',3,1),options=opt)
        (d/'target.xpubin').write_bytes(obj.asm['xpubin'])
        r.update(passed=True,binary=hashlib.sha256(obj.asm['xpubin']).hexdigest())
    except Exception as e:
        r.update(passed=False,error=str(e)[-720:])
        traceback.print_exc()
    r.update(files={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in d.iterdir() if p.is_file()})
    res.append(r)
    Path('results.json').write_text(json.dumps(res,indent=2))
'''
def execute(k):
    cases=[[n,x,True,'fp32'] for n,x in [(13,128),(18,128),(16,128),(18,32),(13,32)]]
    if k in ('base','M197'):cases+=[[n,128,False,'fp32']for n in (13,18)]
    return local(k,'pool-isolate',{'probe.py':fixture,'compile.py':compile2,'plan.json':json.dumps(cases)},['compile.py'])
if __name__=='__main__':
    with ThreadPoolExecutor(3)as ex:
        for r in ex.map(execute,['base','U12','loops','M197','M175']):assert not r['rc']
