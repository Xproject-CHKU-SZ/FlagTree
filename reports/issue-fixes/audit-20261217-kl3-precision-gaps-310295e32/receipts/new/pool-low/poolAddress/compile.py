import json,hashlib,os,re,traceback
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
