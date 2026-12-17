"""Additional external tests, attached to the prior tested compiler trees without rebuilding them."""
from pool_more import *
import sem_run
from loc17 import *
row0=(H/'source/test_row_window.py').read_text().split('def _compile(')[0]
row0=row0[row0.index('@triton.jit'):].strip()
row1=(T/'contrast/recheck-115/full-rows/rowAllExact/test_row_window.py').read_text().split('def _compile(')[0]
row1=row1[row1.index('@triton.jit'):].strip().replace('def _row_softmax','def _full_softmax')
row='''"""Public in-place result, short rows, inactive programs and whole tiles. KL3 only."""
import torch
import triton
import triton.language as tl
import pytest

'''+row0+'\n\n'+row1+'''

@pytest.mark.parametrize("dtype", [torch.float32,torch.float16,torch.bfloat16])
@pytest.mark.parametrize("cols,width", [(16,12),(32,28),(16,16),(32,32)])
@pytest.mark.parametrize("scalar", [False,True])
def test_rows(dtype,cols,width,scalar):
    assert triton.runtime.driver.active.get_current_target().arch == 3
    masked = cols != width
    rows = 144 if masked else 128
    op = _row_softmax if masked else _full_softmax
    # Data and guard values are exactly representable in all three formats.
    i=torch.arange(rows*width).view(rows,width)
    data=(((i*7+i//width*3)%17)-8).float()/8
    guard=128*width
    source=torch.full((rows*width+2*guard,),-73.,dtype=dtype)
    source[guard:-guard]=data.flatten().to(dtype)
    work=source.cuda()
    ref=work[guard:-guard].view(rows,width).float().softmax(1).cpu()
    op[(triton.cdiv(rows,128),)](work[guard:-guard],rows,width,128,cols,
                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)
    got=work.cpu()
    assert torch.equal(got[:guard],source[:guard]) and torch.equal(got[-guard:],source[-guard:])
    raw=got[guard:-guard].view(rows,width)
    assert raw.dtype==dtype and torch.isfinite(raw).all() and (raw>0).all()
    if dtype==torch.float32:
        assert torch.all((raw-ref).abs()<=0.0003+0.0003*ref.abs())
    else:
        assert torch.equal(raw,ref.to(dtype))
        if dtype==torch.float16:
            # Bound every possible pre-rounding value, without inferring it from the midpoint.
            for v in (-torch.inf,torch.inf):
                neighbor=torch.nextafter(raw,torch.full_like(raw,v)).float()
                bound=(raw.float()+neighbor)*0.5
                assert torch.all((bound-ref).abs()<=0.003+0.003*ref.abs())
'''
def unmasked():
 s=(Y/'receipts/pending-fixtures/U26bfix/test_masked_local_load.py').read_text()
 s=s[:s.index('    keep = cols < n')]+'''    values = tl.load(source_ptr)
'''+s[s.index('    tl.store(result_ptr'):]
 s=s.replace('src, dst, n, R:', 'src, dst, R:').replace('DT: tl.constexpr, MODE: tl.constexpr','DT: tl.constexpr').replace('_masked_tile','_full_tile')
 s=s[:s.index('@pytest.mark.parametrize("n,mode,scalar"')]+'''@pytest.mark.parametrize("scalar",[False,True])
def test_unmasked_local_load(dtype,scalar):
    assert triton.runtime.driver.active.get_current_target().arch == 3
'''+s[s.index('    rows, cols = 64, 128'):]
 s=s.replace('tile), n, rows, cols,','tile), rows, cols,').replace('[-1]), mode,','[-1]),').replace('isCloseVectorization=scalar','is_sdnn=False,isCloseVectorization=scalar')
 return s[:s.index('    r, c = torch.arange')]+'''    expected = host.float()
'''+s[s.index('    assert torch.equal(src.cpu()'):]
compile_src='''from scripts.log_archive import LogPath as Path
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
'''
def go17():
 sem_run.ctx.update(T=A,buildroot=broot)
 py=['-m','pytest','-q']
 run=[]
 with ThreadPoolExecutor(3)as ex:
  for k,f,s in [('rowPairChecked','test_rows.py',row),('U26bfix','test_unmasked.py',unmasked())]:
   write(A/'source'/f,s)
   run.append(ex.submit(local,k,'added-collect',{f:s},py+['--collect-only']))
   run.append(ex.submit(local,k,'added-offline',{f:s,'compile.py':compile_src},['compile.py',k]))
   if k=='rowPairChecked':
    cpu=s.replace('    assert triton.runtime.driver.active.get_current_target().arch == 3','    torch.set_num_threads(1)').replace('source.cuda()','source.clone()').replace('cols,\n                 is_sdnn=False,num_warps=8,num_stages=1,buffer_size_limit=512,isCloseVectorization=scalar)','cols)')
    assert 'is_sdnn'not in cpu
    cpu=cpu.replace('parametrize("scalar", [False,True])','parametrize("scalar", [True])')
    run.append(ex.submit(sem_run.ctx['local'],k,'added-interpreter',{f:cpu},py+['--junitxml=suite.xml','--tb=short']))
  print([z.result()['rc']for z in run])
if __name__=='__main__':go17()
