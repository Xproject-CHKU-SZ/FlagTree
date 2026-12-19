"""Offline harness for the single FlagTree pull request #1643 on KL3."""
from pathlib import Path
from decimal import Decimal
import json,os,sys,time,hashlib,importlib.util,subprocess,traceback,tempfile,shutil
from collections import Counter

APP=Path(__file__).resolve().parent
PKG=Path('/opt/backend')
DB=Path('/data')
OUTPUT=Path('/out')
def load(p):return json.loads(p.read_bytes())
def save(p,obj):
 text=json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
 tmp=p.with_suffix('.writing')
 tmp.write_text(text)
 tmp.replace(p)
def require(condition,msg):
 if not condition:raise RuntimeError(str(msg))
def digest(path):
 h=hashlib.sha256()
 with Path(path).open('rb')as f:
  for chunk in iter(lambda:f.read(8<<20),b''):h.update(chunk)
 return h.hexdigest()
def match(path,expected):
 got=digest(path)
 require(got==expected,('SHA-256 mismatch',str(path),got,expected))
 return got
def selftest():
 import numpy as np
 from fp64 import metric,rne
 v=np.array([0x00000000,0x80000000,0x3f808000,0x3f818000,0xbf808000,0xbf818000],dtype=np.uint32)
 expected=np.array([0x00000000,0x80000000,0x3f800000,0x3f820000,0xbf800000,0xbf820000],dtype=np.uint32)
 require(np.array_equal(rne(v.view('float32')).astype('float32').view('uint32'),expected),'tie policy')
 require(metric([1.,3.],[1.,2.])['mae']==.5,'MAE')
 for test in [lambda:match(APP/'identity.json','0'*64),lambda:metric([np.nan],[1.]),lambda:metric([1.,2.],[1.])]:
  try:test()
  except RuntimeError:continue
  raise RuntimeError('negative check accepted')
 return {'ties_and_signed_zero':True,'reject_bad_hash':True,'reject_nan':True,'reject_shape':True}
def check_data(key):
 spec=load(APP/'models.json')[key]
 hub=DB/'hub'/('models--'+spec['model'].replace('/','--'))
 require((hub/'refs/main').read_text().strip()==spec['revision'],'snapshot changed')
 snap=hub/'snapshots'/spec['revision']
 require({str(p.relative_to(snap)) for p in snap.rglob('*')if p.is_file()}==set(spec['files']),'unexpected checkpoint files')
 for rel,expected in spec['files'].items():match(snap/rel,expected)
 for rel,expected in load(APP/'dataset.json').items():match(DB/rel,expected)
 return spec
def environment(device,full=False):
 identity=load(APP/'identity.json')
 require(identity['head']=='725fa477f915c4fe9fc82a8cdea800d2b28a6fdf' and identity['tree']=='3ff84e6d6b569122cb0fce6514ee4a35bb388925','wrong source')
 manifest=Path('/opt/runtime-manifest.json')
 match(manifest,identity['runtime_manifest'])
 expected=load(manifest)
 for rel,want in identity['files'].items():match(PKG/rel,want)
 match(APP/'x-benchmark/assets/eval_config.json',identity['eval_config_sha256'])
 if full:
  for p,h in expected.items():match(p,h)
 for x in ['TRITON_OVERRIDE_DIR','TRITON_KERNEL_OVERRIDE','TRITON_LIBDEVICE_PATH','TRITON_LIBDEVICE_SDNN_PATH','TRITON_XPU_CLANG_PATH','FLAGTREE_P800_TILE_FUSION','FLAGTREE_P800_ENGINE_SCHEDULE','TRITON_INTERPRET']:
  require(not os.environ.get(x),'override not allowed '+x)
 require(os.getenv('XMLIR_LAYER_NORM_ALIGN_GPU')=='1' and os.getenv('FLAGTREE_BACKEND')=='xpu','wrong runtime flags')
 import torch,triton,torch_xmlir,torch_plugin,xpytorch_import_hook
 from triton._C import libtriton
 from triton.backends.xpu import compiler,driver
 from triton.runtime import jit
 native=PKG/'triton/_C/libtriton.so'
 require(Path(libtriton.__file__).resolve()==native,'wrong libtriton.so')
 files=[native,PKG/'triton/backends/xpu/compiler.py',PKG/'triton/backends/xpu/driver.py',PKG/'triton/runtime/jit.py',PKG/'triton/backends/xpu/xpu3/lib/libdevice-xpu3.bc',PKG/'triton/backends/xpu/xpu3/lib/libdevice-xpu3s.bc',Path('/opt/runtime/xpytorch_import_hook.py')]
 for module in [torch_xmlir,torch_plugin,xpytorch_import_hook]:
  require(Path(module.__file__).resolve().is_relative_to('/opt/runtime'),'different XPU runtime')
 for module in [compiler,driver,triton]:
  require(Path(module.__file__).resolve().is_relative_to(PKG),'different triton')
 require('XMLIR--973b654ed-dev+2026091814' in Path('/opt/runtime/torch_xmlir/_versions.txt').read_text(),'wrong XMLIR')
 record=dict(head=identity['head'],tree=identity['tree'],python=sys.version.split()[0],torch=torch.__version__,xmlir='973b654ed-dev+2026091814',full_hashes=len(expected) if full else None,fast=os.getenv('TRITONXPU_BF16_FAST'),flag_gems=False,f06=False)
 if device:
  count=torch.cuda.device_count()
  print('visible device count',count,'nodes',list(Path('/dev').glob('xpu*')),flush=True)
  require(count==1 and torch.cuda.is_available(),'one P800 required')
  import ctypes
  lib=ctypes.CDLL('libcudart.so')
  pci=ctypes.create_string_buffer(64)
  require(lib.cudaDeviceGetPCIBusId(pci,64,0)==0,'PCI query failed')
  record['pci']=pci.value.decode().lower()
  expected_bus=os.getenv('BENCH_PCI')
  if expected_bus:require(record['pci'].endswith(expected_bus.lower()[-7:]),('device mismatch',record['pci'],expected_bus))
  record['host_card']=os.getenv('BENCH_PHYSICAL_CARD')
  record['visible_index']=os.getenv('XPU_VISIBLE_DEVICES')
  target=triton.runtime.driver.active.get_current_target()
  require(target.arch==3 and target.warp_size==1,'KL3 required')
  record.update(device=torch.cuda.get_device_name(0),target=str(target))
 mapped=sorted({l.split()[-1] for l in Path('/proc/self/maps').read_text().splitlines() if '/' in l and any(k in l for k in ('libtriton.so','_XMLIRC','libxdnn_pytorch','libxpucuda','libxpuapi.so','libXMLIRRuntime','libxpytorch.so','libcudart.so'))})
 require(str(native) in mapped and len([p for p in mapped if 'libtriton.so' in p])==1,'wrong loaded native library')
 require(all(p.startswith('/opt/runtime/') or p==str(native) for p in mapped),mapped)
 xdnn=next(p for p in mapped if 'libxdnn_pytorch.so' in p)
 require(any('_XMLIRC.' in p for p in mapped),'missing XMLIR')
 files.append(Path(xdnn))
 record.update(libraries=mapped,verified={str(p):match(p,expected[str(p)]) for p in files})
 return record
def check_no_fusion():
 require(not any(x in sys.modules for x in ('flag_gems','f06','triton.experimental.graph_fusion._model_inductor')),'unexpected operator replacement')
def kernels():
 path=PKG/'tests/test_kl3_bf16_rounding.py'
 spec=importlib.util.spec_from_file_location('official_rounding',path)
 mod=importlib.util.module_from_spec(spec)
 sys.modules[spec.name]=mod
 spec.loader.exec_module(mod)
 return mod
def cache_info():
 root=Path(os.environ['TRITON_CACHE_DIR'])
 return {str(p.relative_to(root)):digest(p) for p in sorted(root.rglob('*')) if p.suffix in ('.xpubin','.llir','.xpu','.ttir','.json','.so','.bc') and p.is_file()}
def sweep():
 import torch,numpy as np
 # All sign/exponent/high-significand patterns, crossed with eight discarded suffixes.
 lo=np.array([0,1,0x7ffe,0x7fff,0x8000,0x8001,0xfffe,0xffff],np.uint32)
 u=((np.arange(65536,dtype=np.uint32)[:,None]<<16)|lo).reshape(-1)
 nan=(u & 0x7fffffff)>0x7f800000
 exp=((u+np.uint32(0x7fff)+((u>>16)&1))>>16).astype('uint16')
 trunc=(u>>16).astype('uint16')
 torch_ref=torch.from_numpy(u.view('float32')).bfloat16().view(torch.int16).numpy().view('uint16')
 def bad(b):
  return int(np.count_nonzero(np.where(nan,(b&0x7fff)<=0x7f80,b!=exp)))
 require(bad(torch_ref)==0,'CPU oracle disagreement')
 fn=kernels()._store_only
 x=torch.from_numpy(u.view('float32')).cuda()
 stats=dict(inputs=len(u),nan=int(nan.sum()),cpu_mismatch=bad(torch_ref),truncation_mismatch=bad(trunc),cases=[])
 for width in (1024,2048,4096,8192):
  buf=torch.full((len(u)+128,),-1024.,dtype=torch.bfloat16,device='cuda')
  fn[(len(u)//width,)](x,buf[64:-64],width,num_warps=4,num_stages=1,is_sdnn=False)
  torch.cuda.synchronize()
  got=buf.cpu()
  guard=int(torch.cat((got[:64],got[-64:])).float().ne(-1024.).sum())
  bits=got[64:-64].view(torch.int16).numpy().view('uint16')
  wrong=np.where(nan,(bits&0x7fff)<=0x7f80,bits!=exp)
  ties=((u&65535)==32768)&~nan
  stats['cases'].append(dict(block=width,mismatch=bad(bits),nan_class=int(np.count_nonzero(wrong&nan)),ties=int(np.count_nonzero(wrong&ties)),guard_changed=guard))
 return stats
def unit(rec,out):
 import pytest
 fast=rec['mode']=='fast'
 tests=sorted((PKG/'tests').glob('test*.py')) if not fast else [PKG/'tests/test_kl3_bf16_rounding.py']
 class Observer:
  def __init__(self):self.tests={}
  def pytest_runtest_logreport(self,report):
   if report.when=='call' or report.outcome!='passed':self.tests[report.nodeid]=report.outcome
 o=Observer()
 rc=pytest.main(['-q','-p','no:cacheprovider','--tb=short','--disable-warnings',*map(str,tests)],plugins=[o])
 rec.update(tests=o.tests,pytest_exit=int(rc),passed=sum(s=='passed'for s in o.tests.values()))
 require(not rc and rec['passed']==len(o.tests)==(9 if fast else 59),'failed, skipped, or incomplete official tests')
 from probe import capture,confirm
 capture(rec,out);confirm(rec)
def run_child(mode,out):
 fresh=Path(tempfile.mkdtemp(prefix='kl3-'))
 for env,sub in [('TRITON_CACHE_DIR','triton'),('FLAGTREE_DSA_CACHE','dsa'),('TRITON_DUMP_DIR','dumps'),('XDG_CACHE_HOME','xdg'),('TMPDIR','tmp'),('HF_HOME','hf'),('HF_DATASETS_CACHE','datasets'),('HF_MODULES_CACHE','modules'),('TORCHINDUCTOR_CACHE_DIR','inductor')]:
  os.environ[env]=str(fresh/sub);(fresh/sub).mkdir()
 if mode=='fast':os.environ['TRITONXPU_BF16_FAST']='1'
 else:os.environ.pop('TRITONXPU_BF16_FAST',None)
 out.mkdir(parents=True,exist_ok=False)
 rec=dict(mode=mode,started=time.time(),success=False)
 try:
  rec['environment']=environment(mode not in ('check','inputs'),mode=='check')
  if mode=='inputs':
   rec['revisions']={n:check_data(n)['revision'] for n in load(APP/'models.json')}
  elif mode in ('default','fast'):unit(rec,out)
  elif mode=='check':rec['selftest']=selftest()
  else:
   from fp64 import perform
   key,lane=mode.split('-')
   rec['model']=perform(key,lane,out)
   if lane=='fp32':require(rec['model']['pr_store']['wrong_bits']==0,'incorrect PR store')
  check_no_fusion()
  rec['success']=True
 except BaseException:
  rec['error']=traceback.format_exc()[-4000:]
  raise
 finally:
  rec.update(seconds=round(time.time()-rec['started'],3),artifacts=cache_info())
  save(out/'result.json',rec)
  print('RESULT',mode,rec['success'],rec.get('passed'),rec.get('comparison'),flush=True)
def main():
 args=sys.argv[1:] or ['help']
 if args[0]=='help':
  print('FlagTree #1643 · P800 KL3\n  check | inputs | cpu [bge mpnet instructor] | unit | device [bge mpnet instructor] | all\n  /out must be writable, /data contains the three pinned checkpoints.')
  return
 names=list(load(APP/'models.json'))
 lanes=('fp32','fp16','bf16')
 allowed=[k+'-'+v for k in names for v in lanes]
 if args[0]=='_child':
  require(len(args)==2 and args[1] in allowed+['check','inputs','default','fast'],'invalid mode')
  run_child(args[1],OUTPUT/args[1]);return
 require(args[0] in ('check','inputs','unit','cpu','device','all','default','fast') or args[0] in allowed,'unknown action')
 keys=args[1:]or names
 require(len(set(keys))==len(keys) and all(k in names for k in keys),'unknown model or duplicate')
 require(len(args)==1 or args[0] in ('cpu','device','all'),'unexpected arguments')
 actions=['check','inputs'] if args[0]=='all' else []
 if args[0] in ('cpu','all'):actions+=[k+'-cpu64'for k in keys]
 if args[0]in ('unit','all'):actions+=['default','fast']
 if args[0] in ('device','all'):actions+=[k+'-'+lane for k in keys for lane in lanes]
 if not actions:actions=args
 require(not any((OUTPUT/a).exists()for a in actions),'use a fresh /out directory')
 for a in actions:
  print('RUN',a,flush=True)
  if a.endswith('-cpu64'):
   script='import sys,runpy;sys.path.append(sys.argv.pop(1));sys.argv[0]="fp64.py";runpy.run_path("fp64.py",run_name="__main__")'
   code=subprocess.call([sys.executable,'-S','-c',script,str(Path(sys.prefix)/'lib/python3.10/site-packages'),a.split('-')[0]],env=dict(os.environ,OMP_NUM_THREADS='12',MKL_NUM_THREADS='12',OPENBLAS_NUM_THREADS='2',XPU_VISIBLE_DEVICES='',CUDA_VISIBLE_DEVICES=''))
  else:code=subprocess.call([sys.executable,str(APP/'verify.py'),'_child',a])
  if code:sys.exit(code if code>0 else 1)
 print('COMPLETED',actions)
if __name__=='__main__':main()
