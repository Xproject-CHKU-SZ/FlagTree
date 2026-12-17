from scripts.log_archive import LogPath as Path
import os,re,json,hashlib
import test_row_window as tw
from triton.backends import llvm19_toolchain as tools
import triton._C.libtriton as lib
assert os.path.samefile(lib.__file__,os.environ['TRITON_LIB'])
assert os.environ['XPU_VISIBLE_DEVICES']==os.environ['CUDA_VISIBLE_DEVICES']==''
original=tools.llir_to_asm
def capture(*args,**kw):
    val=original(*args,**kw)
    (dest/'target.s').write_bytes(val.encode() if isinstance(val,str)else val)
    (dest/'kernel.ll').write_text(str(args[0]))
    return val
tools.llir_to_asm=capture
allcases=[]
for dtype in ('fp32','fp16','bf16'):
    for cols,width in [(16,12),(32,28)]:
        dest=Path(f'{dtype}-{width}');dest.mkdir(exist_ok=True)
        os.environ['TRITON_REPRODUCER_PATH']=str((dest/'case.mlir').resolve())
        out=tw._compile(dtype,128,cols,width,True)
        assert (dest/'target.s').is_file()
        (dest/'target.xpubin').write_bytes(out.asm['xpubin'])
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in dest.iterdir()if x.is_file()}
        allcases.append(dict(dtype=dtype,cols=cols,width=width,hashes=hashes))
Path('results.json').write_text(json.dumps(allcases,indent=2))
