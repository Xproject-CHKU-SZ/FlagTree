"""Exercise JIT binding and real compilation. No P800 kernel is dispatched."""
import json,torch,os,triton,hashlib,sys
try:
    from scripts.log_archive import LogPath as Path
except ModuleNotFoundError:
    from pathlib import Path
from triton.runtime import driver
from triton.backends.compiler import GPUTarget
import triton._C.libtriton as lib
assert os.path.samefile(lib.__file__,os.environ['TRITON_LIB'])
assert os.environ['XPU_VISIBLE_DEVICES']==os.environ['CUDA_VISIBLE_DEVICES']==''
class CompileOnly:
    def get_current_device(self):return 0
    def get_current_stream(self,*args):return 0
    def get_current_target(self):return GPUTarget("cuda",3,1)
    get_current_target_inside=get_current_target
driver.set_active(CompileOnly())
from repro import add_one
results=[]
for ty in [torch.float16,torch.bfloat16,torch.float32]:
    for width in [16,32,64,128]:
        x=torch.empty(4*width,dtype=ty)
        y=torch.empty_like(x)
        for callback in [False,True]:
            grids=[lambda m: (4,) for _ in range(4)] if callback else [(4,)]*4
            sizes=[];hashes=[]
            for grid in grids:
                obj=add_one.warmup(x,y,width,grid=grid,num_warps=4,num_stages=1)
                hashes.append(hashlib.sha256(obj.asm['xpubin']).hexdigest())
                sizes.append(len(add_one.device_caches[0][0]))
            results.append(dict(dtype=str(ty),width=width,callback=callback,sizes=sizes,binaries=hashes))
            Path('results.json').write_text(json.dumps(results,indent=2))
print(len(results),[r['sizes']for r in results[:2]])
