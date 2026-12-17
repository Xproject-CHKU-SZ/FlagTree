import json,hashlib,os,sys
from scripts.log_archive import LogPath as Path
import triton, triton.language as tl
from triton.backends import llvm19_toolchain as tool
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
import triton._C.libtriton as lib
assert os.environ['XPU_VISIBLE_DEVICES']==os.environ['CUDA_VISIBLE_DEVICES']==''
assert os.path.samefile(lib.__file__,os.environ['TRITON_LIB'])
old=tool.llir_to_asm
def grab(*args,**kw):
 (d/'kernel.ll').write_text(args[0])
 s=old(*args,**kw)
 (d/'target.s').write_bytes(s if isinstance(s,bytes)else s.encode())
 return s
tool.llir_to_asm=grab
new=sys.argv[1]=='U26both'
if new:from test_masked_local_load import _masked_tile,_full_tile
else:from test_unmasked import _full_tile
out=[]
for t in (['fp32','fp16','bf16']if new else ['fp32']):
 for mode in ([0,1,2,3]if new else [3]):
  for scalar in [0,1]:
   d=Path(f"{t}-{mode}-{scalar}");d.mkdir()
   os.environ['TRITON_REPRODUCER_PATH']=str((d/'case.mlir').resolve())
   sig=dict(src='tensordesc<'+t+'[64,128]>',dst='tensordesc<fp32[64,128]>')
   params=dict(R=64,C=128,DT=dict(fp32=tl.float32,fp16=tl.float16,bf16=tl.bfloat16)[t])
   if mode!=3:
    sig['n']='i32';params['MODE']=mode
   src=ASTSource(_full_tile if mode==3 else _masked_tile,signature=sig,constexprs=params)
   r=dict(dtype=t,mode=mode,scalar=scalar)
   try:
    obj=triton.compile(src,target=GPUTarget('cuda',3,1),options=dict(num_warps=4,num_stages=1,is_sdnn=False,isCloseVectorization=bool(scalar),grid=(1,)))
    bin=obj.asm['xpubin']
    (d/'target.xpubin').write_bytes(bin)
    r['binary']=hashlib.sha256(bin).hexdigest()
   except Exception as ex:r['error']=str(ex)[:620]
   r['files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in d.iterdir() if p.is_file()}
   out.append(r)
Path('results.json').write_text(json.dumps(out,indent=2))
print(len(out),sum('binary'in x for x in out))
