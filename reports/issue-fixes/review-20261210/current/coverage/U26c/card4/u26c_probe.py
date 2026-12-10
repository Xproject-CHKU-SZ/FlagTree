import ctypes
import hashlib
import json
import runpy
import sys
from pathlib import Path
import torch
import triton
from triton._C import libtriton
from large import run

out=Path(sys.argv[1])
expected_pci=sys.argv[2]
expected_native=sys.argv[3]
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
assert sha(libtriton.__file__)==expected_native
torch.set_num_threads(1)
torch.cuda.set_device(0)
assert torch.cuda.device_count()==1 and triton.runtime.driver.active.get_current_target().arch==3
xre=ctypes.CDLL('libxpurt.so')
def identity():
    device=ctypes.c_int(-1)
    packed=ctypes.c_uint64()
    assert xre.xpu_current_device(ctypes.byref(device))==0
    assert xre.xpu_device_get_attr(ctypes.byref(packed),0,device.value)==0
    v=packed.value
    bdf=f'{v>>16:04x}:{v>>8&255:02x}:{v>>3&31:02x}.{v&7:x}'
    assert bdf==expected_pci
    return {'device':device.value,'pci':bdf}
r={'pre':identity(),'libtriton_sha256':expected_native,'tests':{}}
for typ in ['float16','bfloat16']:
    r['tests'][typ]=run(getattr(torch,typ))
    (out/'large-results.json').write_text(json.dumps(r,indent=2)+'\n')
r['post']=identity()
(out/'large-results.json').write_text(json.dumps(r,indent=2)+'\n')
sys.argv=['regression.py',str(out/'matrix.json')]
runpy.run_path(str(Path(__file__).parent/'regression.py'),run_name='__main__')
