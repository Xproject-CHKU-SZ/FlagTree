from scripts.log_archive import LogPath as Path
import triton, triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
import triton._C.libtriton as lib
import sys,os,hashlib,json
assert os.path.samefile(lib.__file__,os.environ['TRITON_LIB'])
assert os.environ['CUDA_VISIBLE_DEVICES']==os.environ['XPU_VISIBLE_DEVICES']==''
out=[]
for ty in ('fp32','fp16','bf16'):
 for scalar in (False,True):
  for c,w in ([(128,128)] if sys.argv[1]=='U26bfix'else [(16,12),(32,28),(16,16),(32,32)]):
   if c==128:
    from test_unmasked import _full_tile
    src=ASTSource(_full_tile,signature=dict(src='tensordesc<'+ty+'[64,128]>',dst='tensordesc<fp32[64,128]>'),constexprs=dict(R=64,C=128,DT={'fp32':tl.float32,'fp16':tl.float16,'bf16':tl.bfloat16}[ty]))
    opt=dict(num_warps=4,num_stages=1,is_sdnn=False,isCloseVectorization=scalar,grid=(1,))
   else:
    if scalar and c!=w:continue # already captured under the exact tree
    from test_rows import _row_softmax,_full_softmax
    rows=144 if c!=w else 128
    src=ASTSource(_row_softmax if c!=w else _full_softmax,signature={'x':'*'+ty},constexprs=dict(ROWS=rows,WIDTH=w,BLOCK=128,COLS=c),attrs={(0,):[('tt.divisibility',16)]})
    opt=dict(num_warps=8,num_stages=1,is_sdnn=False,isCloseVectorization=scalar,buffer_size_limit=512)
   r=dict(dtype=ty,cols=c,width=w,scalar=scalar)
   try:
    b=triton.compile(src,target=GPUTarget('cuda',3,1),options=opt).asm['xpubin']
    name=f'{ty}-{c}-{w}-{int(scalar)}.xpubin'
    Path(name).write_bytes(b)
    r.update(binary=hashlib.sha256(b).hexdigest(),file=name)
   except Exception as ex:
    r.update(error=str(ex)[:540])
   out.append(r)
Path('results.json').write_text(json.dumps(out,indent=2))
print(len(out),sum('binary'in item for item in out))
assert all('binary'in item for item in out)
