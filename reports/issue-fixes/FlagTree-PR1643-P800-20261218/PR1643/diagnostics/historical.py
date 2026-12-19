"""Run the unmodified PR probe kernels on the *external* pre-PR compiler only."""
from verify import *
from fp64 import *
from probe import capture
import ctypes
old={'triton/backends/xpu/compiler.py':'cab688a727b5ba235acd1c0b180a9048b0e2b43e3e49d9b2ab76d83c90915a9a','triton/_C/libtriton.so':'6d0c650dfcef7b4138d63577fc3adfc7055ec999bee048cccbd230dae143c2de'}
for name,want in old.items():match(PKG/name,want)
for name,want in load(APP/'identity.json')['files'].items():
 if name not in old:match(PKG/name,want)
label=sys.argv[1]
out=OUTPUT/label
out.mkdir()
tmp=Path(tempfile.mkdtemp(prefix='control-'))
for k in ('TRITON_CACHE_DIR','FLAGTREE_DSA_CACHE','XDG_CACHE_HOME','TMPDIR'):
 (tmp/k).mkdir()
 os.environ[k]=str(tmp/k)
os.environ.pop('TRITONXPU_BF16_FAST',None)
from triton._C import libtriton
from triton.backends.xpu import compiler
import triton
require(Path(libtriton.__file__)==PKG/'triton/_C/libtriton.so' and Path(compiler.__file__)==PKG/'triton/backends/xpu/compiler.py','baseline path differs')
require(torch.cuda.device_count()==1 and triton.runtime.driver.active.get_current_target().arch==3,'KL3 required')
lib=ctypes.CDLL('libcudart.so')
pci=ctypes.create_string_buffer(64)
require(lib.cudaDeviceGetPCIBusId(pci,64,0)==0 and pci.value.decode().lower().endswith(os.getenv('BENCH_PCI').lower()[-7:]),'PCI mismatch')
record=dict(source='6380a8882c7baf29e932801a9e908a67c31c53d0',libraries=old,pci=pci.value.decode(),embeddings={})
capture(record,out)
for key in load(APP/'models.json'):
 actual=OUTPUT/(key+'-fp32')
 reference=OUTPUT/(key+'-cpu64')
 x=blob(actual/'values.npy')
 r=blob(reference/'values.npy')
 a,b=load(actual/'metrics.json'),load(reference/'metrics.json')
 require(a['data']==b['data'] and arrhash(x)==a['output_sha256'] and arrhash(r)==b['output_sha256'],'unmatched input')
 d=out/key;d.mkdir()
 store=round_values(x,r,d)
 require(store['inputs']==a['pr_store']['inputs'],'actual operands differ')
 record['embeddings'][key]=store
 print(key,store['wrong_bits'],store['blocks'][1]['stored_vs_cpu64']['mae'])
record['artifacts']=cache_info()
check_no_fusion()
save(out/'result.json',record)
print('control complete')
