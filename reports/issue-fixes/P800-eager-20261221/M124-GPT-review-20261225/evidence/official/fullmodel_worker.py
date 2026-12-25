import sys
sys.path.insert(0,'.')
from scripts.log_archive import LogPath as Path
import os,sys,re,time,datetime,json,hashlib,collections,subprocess,shutil,pathlib
now=lambda:datetime.datetime.now().astimezone().isoformat(timespec='seconds')
root=Path('/home/f/Documents/FlagTree')
assert root.samefile('.') and os.path.ismount('/run/media/f/f')
q=root/'work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed'
testdir=q/'review/m124-single-card-20261224'
casepath=root/'review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009'
v=casepath/'vendor-code'
ix=root/'reports/FlagTree问题修复索引.md'
manual=root.parent/'P800-document'
def rd(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):
 p=Path(p)
 s=json.dumps(d,ensure_ascii=False,indent=2)+'\n'
 if p.exists():
  assert p.read_text()==s
  return
 temp=p.with_name('.'+p.name+str(time.time_ns()))
 temp.write_text(s);os.replace(temp,p)
print(now(),flush=True)
import zipfile,stat,tarfile,io,fnmatch
g=casepath.parents[1]
launchpath=g/'launches'/(casepath.name+'.json')
ownerdir=testdir/'card0-owner-20261225'
prev=casepath/'P800-M124-PC-67112284.zip'
def showdir(p):
 print(str(p.relative_to(root)) if p.is_relative_to(root) else str(p),[(x.name,x.stat().st_size if x.is_file()else 'dir')for x in sorted(p.iterdir())][:80])
old= root/'work/2026-12-17/m124-summary-check/P800-M124-20261128.zip'
treepkg=root/'work/2026-11-29/FlagTree-main-92f8c7574-复现包.zip'
l=rd(launchpath)
st=rd(casepath/'model/status.json')
rel=root/'reports/issue-fixes/submission-20261216-kl3-precision-310295e32'
pack1=rel/'repro/M124-repro.zip'
pack2=rel/'repro/M124-precision.zip'
prior=g/'results'/l['original']
hist0=g/'results'/rd(testdir/'integrated-input.json')['original']
early=g/'results/4d878f30dd28723fd736-float32-1795802893991465245'
base=rd(testdir/'same-device-baseline.json')
files=l['source_sha256']
fix=g/'layernorm-vector-fix-20261124'
lib=rel.parent/'submission-20261215-kl3-independent/evidence/remaining/libs.json'
libhash=l['runtime']['native_sha256']
fm=rd(fix/'compiler/manifest.json')
prec=root/'work/2026-12-16/issue-pr-summary/concise/grouped/official-final/precision-final'
import ast,base64,zlib,hashlib,csv,posixpath
alt=prec/'verify-misses/base/M124'
off=root/'work/2026-12-15/issue-pr-summary/official/base'
ob=rd(alt/'request.json')
imf=next(ownerdir.glob('image-preflight-*.json'))
evf=next(ownerdir.glob('eval-data-*.json'))
ds=rd(evf);check=rd(imf)
xd=g/'x-benchmark-latest/x_benchmark'
art=root/'work/2026-11-29/f06-749-routes1/failure-retests/fault-jina'
outname='P800-M124-Jina-20261225'
dest=casepath/(outname+'.zip')
def digest(x):return hashlib.sha256(x).hexdigest()
def encoded(obj):return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8')
A='01-Jina-FP32-1224/';B='02-runtime/';C='03-FlagTree-FP16-1216/';D='04-history/';E='05-batch4.7/'
bundle={}
provenance={}
def put(name,value,source=''):
 assert name not in bundle and not name.startswith('/') and '..' not in name.split('/')and len(name)<165, name
 if isinstance(value,pathlib.PurePath):
  source=source or str(value.relative_to(root))
  value=value.read_bytes()
 elif type(value)==str:value=value.encode('utf8')
 elif isinstance(value,(dict,list)):value=encoded(value)
 assert type(value)==bytes
 bundle[name]=value
 if source:provenance[name]=source
def add(prefix,folder,paths):
 for name in paths:put(prefix+name,folder/name)
sys.path.insert(0,str(q));sys.argv=['worker.py','1','8731']
import worker as w
import active_scope as ascope
import types,inspect,fcntl
plan=rd(testdir/'integrated-image-plan.json')
bdir=testdir/'reservation-4'
b13=root/'work/2026-12-19/pr32-f06-749/unified/delegated-tuning/paired/operators/auto/joint/reunion/build13'
batch=g/'results/pr32-f06-749-20261224-build13-reunion'
h=types.SimpleNamespace(b13=b13,q=b13/'whole749',batch=batch,scope=ascope)
officialcase=testdir/'official-jina-20261225'
officialcase.mkdir(exist_ok=True)
originalcase=officialcase
officialcase=originalcase/'host1-card6'
officialcase.mkdir(exist_ok=True)
card_1=rd(g/'continuation-20261125/personal-docker-43.179.154.78.json')
siteroot='/root/miniconda/envs/python310_torch29_cuda/lib/python3.10/site-packages'
def personal_py(src,*args,timeout=90):
 return w.docker('exec',w.cid,'python','-IBS','-c',src,*args,timeout=timeout)
c=int(os.environ.get('JINA_CARD','5'))
assert w.h=='43.179.154.78' and w.cid==card_1['container_id'] and card_1['state']=='verified' and root.samefile('.')
assert rd(originalcase/'reservation-2/release.json')['closed'] and not (originalcase/'official-dispatch.json').exists() and rd(Path(rd(originalcase/'selected.json')['folder'])/'experiment.json')['model_started'] is False
assert not (originalcase/'PAUSE').exists() and not (originalcase/'release.request').exists()
freshdir=root/"work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225"
checkout=freshdir/'FlagTree'
base2=freshdir/'xpu-build'
verified_git=rd(freshdir/'git-proof.json')
ver=verified_git['head']
installed=rd(base2/'installed-source-build.json')
assert installed['commit']==ver=="4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2"==verified_git['ls_remote_main']
assert installed['tree']==verified_git['tree']=="ac002f0cb0b0107296acd2e798ab136c30e7fce6"
assert verified_git['source']=='https://github.com/flagos-ai/FlagTree.git' and verified_git['fsck_passed']
assert not any(verified_git[k] for k in ['blob_or_mode_differences','extra_files','git_status'])
def ck_git(*args):
 return subprocess.check_output(['git','--no-replace-objects','--no-optional-locks','-C',str(checkout),*args]).decode().strip()
assert ck_git('rev-parse','HEAD')==ver and ck_git('rev-parse','HEAD^{tree}')==installed['tree']
assert not ck_git('status','--porcelain','--untracked-files=all') and not ck_git('ls-files','--others')
last=originalcase/'FlagTree-official'
assert not (last/'main-dispatch.json').exists() and not (last/'main-selected.json').exists()
assert rd(base2/'success.json')['base']==ver and rd(base2/'success.json')['object_cache_hits']==0
assert rd(base2/'success.json')['changed']=={} and rd(base2/'success.json')['patches']=={}
assert sha(base2/'site-manifest.json')==installed['sha256']
siteroot=installed['path']
assert siteroot==l['env']['BENCH_ROOT']+'/validation/FlagTree-upstream-'+ver[:12]+'-jina/site'
stock=installed['lib']
assert stock==sha(base2/'build/libtriton.so') and stock not in [libhash,'28942c20acad0edde742553da22936974602cabc26b132ba23be30f6bbe87f5a']
assert installed['compiler']==sha(checkout/'third_party/xpu/backend/compiler.py')
first_pass=base2
first_model=Path(rd(first_pass/'main-selected.json')['folder'])
assert rd(first_pass/'reservation-1/release.json')['closed'] and rd(first_model/'native-after.json')['rc']==0 and not rd(first_model/'model-result.json')['device_error']
assert 'triton.experimental.graph_fusion' in rd(first_model/'model/status.json')['error']
base2=freshdir/'official-pytorch'
torchinfo=rd(base2/'torch-isolated.json')
torchsrc=rd(base2/'torch-source.json')
torchroot=torchinfo['root']
assert torchroot==str(Path(siteroot).parent/'torch-v2.9.0-record')
assert torchinfo['archive']==torchsrc['zip_sha256'] and torchinfo['matched_record'] and not torchinfo['mismatch_count']
assert torchinfo['active_files']==2018 and torchsrc['record_sha256']==torchinfo['record']
second_pass=base2
last_label=rd(second_pass/'main-selected.json')['label']
last_model=Path(rd(second_pass/'main-selected.json')['folder'])
assert last_label==last_model.name and rd(second_pass/'reservation-1/release.json')['closed']
assert rd(last_model/'native-after.json')['rc']==0 and not rd(last_model/'model-result.json')['device_error']
assert 'libLLVM.so.19.1' in rd(last_model/'model/status.json')['error']
base2=freshdir/'official-fullmodel-noop'
tools_receipt=rd(base2/'llvm-runtime.json')
assert tools_receipt['all_passed'] and len(tools_receipt['checks'])==11 and tools_receipt['path']==str(Path(siteroot).parent/'kit')
import continuation_resources as res
capacity_check=inspect.getsource(res.read_shared_capacity)+'\n'+inspect.getsource(res.shared_capacity_available)+"""
import json
v=read_shared_capacity()
print(json.dumps(dict(sample=v,ready=shared_capacity_available(v))))
"""
def capacity(folder):
 for attempt in range(12):
  v=json.loads(personal_py(capacity_check))
  save(folder/('capacity-'+str(time.time_ns())+'.json'),dict(v,at=now()))
  if v['ready'] and v['sample']['load']<0.8*v['sample']['cpus']:return
  leased();time.sleep(6)
 raise RuntimeError('shared host pressure before dispatch')
modelid='4d878f30dd28723fd736'
hostmap=rd(w.f06.parent/'idle-card-scan-20261117/hosts.json')[w.h]
pci=hostmap['pci'][str(c)]
nodemap=rd(w.f06/'host-device-node-mappings.json')['hosts'][w.h]
match=[n for n,d in nodemap.items() if d['device'].lower().endswith(pci.lower())]
assert len(match)==1,match
node=match[0]
rdev=f"{nodemap[node]['major']}:{nodemap[node]['minor']}"
assert (w.build_machine(c,officialcase,None).pci,str(w.build_machine(c,officialcase,None).node))==(pci,node)
remote=l['env']['BENCH_ROOT']
assert (w.build_machine(c,officialcase,None).pci,w.build_machine(c,officialcase,None).node)==(pci,node)
def prepareenv(out):
 env=dict(l['env'])
 for k in ['CUDA_VISIBLE_DEVICES','XPU_VISIBLE_DEVICES','BENCH_PHYSICAL_CARD']:env[k]=str(c)
 env.update(BENCH_HOST=w.h,BENCH_DEVICE_NODE=node,BENCH_PCI=pci,BENCH_OUT=out,F06_ROUTE_CACHE_DIR=out+'/f06-route-cache',PYTHONPATH=siteroot+':'+torchroot,BENCH_TORCH_ROOT=torchroot,F06_EXPECTED_NATIVE_SHA256=stock)
 env={k:v for k,v in env.items() if not k.startswith('F06_')}
 env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',BENCH_STOCK_SITE=siteroot,BENCH_STOCK_COMMIT=ver,BENCH_XPU_COMPILER=installed['compiler'],BENCH_INPUT_HASH=digest(json.dumps(st['input_manifest'],sort_keys=True).encode()))
 return env
from scripts.log_archive import pack
lock=w.inv.coord.LOCKS/(w.h+f'-card{c}.comparison')
inode=lock.stat().st_ino
def scope_stop(p):
 if not p.exists():return False
 if p!=h.batch/'fleet/STOP.json':return True
 # A different scheduler stopped its own slot on card 3 due to an AttributeError.
 # The file and all its state remain owned by that scheduler.
 if sha(p)!='a225aa29e2f7b5395ce1fcc15a9537fd05a0ce79d81f9e0189a5adc48654859b':return True
 slot=p.parent/rd(p)['folder']
 closed=rd(slot/'release.json')
 live=rd(slot/'live.json')
 if (closed['host'],closed['card'])!=(1,3) or (closed['host'],closed['card'])==(w.i,c):return True
 if not closed['closed'] or closed['comparison'] or closed['native'] or live['state']!='closed':return True
 receipt=rd(slot/'stop.json')
 log=root/receipt['log']
 if sha(log)!='eb7ca9b1498c9aafc43e3ba8f3145dc183664c98d9658117da443cd6ae744e0f':return True
 return "AttributeError: 'Machine' object has no attribute 'out'" not in log.read_text()
def scope():
 assert not sys.flags.optimize and root.samefile('.') and os.path.ismount('/run/media/f/f')
 assert not w.stop_requested() and w.i==1 and w.h=='43.179.154.78'
 assert not any(scope_stop(p/k) for p in (originalcase,first,officialcase,base2,first_pass,second_pass,freshdir,testdir,h.batch,h.batch/'fleet',h.q,h.b13/'ltplan/order') for k in ('release.request','STOP.json','PAUSE','pause','drain','stop.json','pause-dispatch'))
 h.scope.assert_card_allowed(w.h,c)
 assert c not in w.card_marks.excluded(w.h)
 assert lock.stat().st_ino==inode and not w.inv.locked(w.h,c,'lock')
 assert rd(w.recovery_state.proof_path(w.h,c))['state']=='passed'
def leased():
 scope()
 assert w.inv.locked(w.h,c,'comparison')
 note=rd(officialcase/'lease.json')
 assert note['physical_card']==c and note['ip']==w.h and note['inode']==inode and note['pci']==pci and note['node']==node
 assert os.path.samestat(os.stat('/proc/%d/fd/%d'%(note['pid'],note['fd'])),lock.stat())
def gate_once(folder,name):
 leased()
 mm=w.build_machine(c,folder,None)
 assert mm.pci==pci and str(mm.node)==node
 probes=next(ast.literal_eval(s.value)for s in ast.parse((h.b13/'p800/host_observe11.py').read_text()).body if isinstance(s,ast.Assign) and any(getattr(t,'id','')=='observe'for t in s.targets))
 for ix in range(3):
  cross=json.loads(w.t.remote(['python3','-IB','-c',probes,json.dumps({str(c):pci}),w.cid],sudo=True,timeout=45))
  w.save(folder/(name+'-rdev.json'),dict(cross,at=now()))
  assert cross['all_namespaces'] and not cross['errors'] and cross['project_running']
  a,=cross['devices']
  assert (a['card'],a['node'],a['pci'],a['rdev'])==(c,node,pci,rdev)
  if a['owners']:
   q="import json,sys\nfor pid in json.loads(sys.argv[1]):\n try:\n  env=open('/proc/%d/environ'%pid,'rb').read().split(b'\\0')\n  ev=dict(x.split(b'=',1) for x in env if b'=' in x)\n  cg=open('/proc/%d/cgroup'%pid).read().strip()\n  print(json.dumps(dict(pid=pid,phys=ev.get(b'BENCH_PHYSICAL_CARD',b'').decode(),cg=cg)))\n except Exception as e: print(json.dumps(dict(pid=pid,error=repr(e))))"
   rows=[json.loads(l) for l in w.t.remote(['python3','-IB','-c',q,json.dumps(a['owners'])],sudo=True,timeout=30).splitlines() if l.strip()]
   assert all(x.get('phys') and x['phys']!=str(c) and w.cid in x.get('cg','') for x in rows),rows
   w.save(folder/(name+'-cross-owners.json'),dict(at=now(),card=c,owners=a['owners'],evidence=rows))
  if cross['unchanged']:break
  time.sleep(1)
 assert cross['unchanged']
 w.gate(mm,name)
 t=rd(folder/(name+'.json'))
 assert all(t['checks'].values())and t['physical_card']==c and t['lease']and not t['native']
 assert sorted(int(y['pid'])for y in t.get('openers',[]))==sorted(a['monitors'])
 assert pci[5:].lower() in t['smi'].lower()
 leased()
def gate(folder,name):
 for i in range(6):
  leased()
  try: gate_once(folder,name)
  except Exception as exc:
   print('gate_retry',name,i,repr(exc)[:240],flush=True)
   if i>=5: raise
   time.sleep(3+i*2)
   continue
  return
 raise RuntimeError('insufficient clean scans')
def hold(reason,folder,device=False):
 msg=dict(reason=reason,ip=w.h,card=c,at=now(),folder=str(folder))
 w.save(officialcase/'STOP.json',msg)
 if device:
  w.save(folder/'hold.json',msg)
  w.save(q/f'quarantine/1-{c}.json',dict(host=w.h,card=c,reason=reason,at=msg['at'],evidence=str(folder)))
  w.card_marks.mark(w.h,c,reason=reason,source='m124_official_jina',note='Jina FP32 stock FlagTree: '+str(folder/'hold.json'))
sys.path[:0]=[str(prior),str(g),str(g.parent/'shape-regression-20261115')]
import host_occupancy as ho
from benchmark_sources import FILES
assert Path(ho.__file__).samefile(prior/'host_occupancy.py') and ho.protocol()==l['host_occupancy']
sup=inspect.getsource(ho.wait_for_owned_case)
assert digest(sup.encode())==l['owned_supervision_sha256']
def get_payload():
 t=ast.parse((prior/'launch_case.py').read_text())
 raw=next(ast.literal_eval(n.value)for n in t.body if isinstance(n,ast.Assign)and isinstance(n.value,ast.Constant)and any(getattr(a,'id','')=='payload'for a in n.targets))
 assert set(FILES)==set(files)-{'inventory.json'}
 src=raw.replace('OWNED_CASE_SUPERVISION',sup).replace('SOURCE_FILES',repr(tuple(FILES)))
 assert src.count('base64.b64decode(sys.argv[7])')==1
 src=src.replace('base64.b64decode(sys.argv[7])','base64.b64decode(pathlib.Path(sys.argv[7]).read_bytes())')
 compile(src,'archived-launcher','exec')
 return src
payload=get_payload()
payload=payload[:payload.index("subprocess.run(['cc'")]+payload[payload.index('def wait_for_owned_case('):]
assert "env['LD_PRELOAD']" not in payload
first=officialcase
officialcase=base2/'reservation-1'
assert rd(first/'reservation-3/release.json')['closed']
assert rd(Path(rd(first/'vanilla-selected.json')['folder'])/'correction.json')['only_own_erroneous_marker']
assert rd(first/'reservation-2/release.json')['closed'] and not (first/'reservation-2/item-active.json').exists()
stock_suffix="    state.update(execution_mode='torch_inductor',official_control=True,probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())\n    phase('stock_inductor_setup')\n    import triton, triton._C.libtriton, triton.backends.xpu.compiler\n    import torch._inductor.config as inductor_config\n    inductor_config.triton.descriptive_names=False\n    state['compile_settings']=dict(triton_descriptive_names=False,unique_kernel_names=inductor_config.triton.unique_kernel_names)\n    state['forward_entries']=[getattr(adapter.forward,'__qualname__','adapter.forward')]\n    import torch._inductor.metrics as metrics\n    from torch._dynamo.utils import counters\n    def check_backend():\n        import sys as _sys\n        torch_root=os.environ['BENCH_TORCH_ROOT']\n        observed={n:str(m.__file__) for n,m in list(_sys.modules.items()) if n in ('torch','torch._dynamo.eval_frame','torch._inductor.codecache','torch._inductor.fx_passes.pre_grad','torch._inductor.select_algorithm','torch._inductor.autotune_process','torch._inductor.runtime.benchmarking') and getattr(m,'__file__',None)}\n        state['pytorch_origins']=observed\n        assert observed['torch']==torch_root+'/torch/__init__.py' and all(n.startswith(torch_root+'/torch/') for n in observed.values())\n        state['compiler']=dict(path=triton.__file__,version=triton.__version__,\n            origin='flagos-ai/FlagTree',commit=os.environ['BENCH_STOCK_COMMIT'],\n            lib=triton._C.libtriton.__file__,backend_source=triton.backends.xpu.compiler.__file__,\n            backend_sha256=hashlib.sha256(Path(triton.backends.xpu.compiler.__file__).read_bytes()).hexdigest(),\n            overlay_modules={k:str(v.__file__) for k,v in sys.modules.copy().items() if (k=='triton' or k.startswith('triton.')) and getattr(v,'__file__',None) and not str(v.__file__).startswith(os.environ['BENCH_STOCK_SITE']+'/triton/') and not str(v.__file__).startswith(str(OUT)+'/')},\n            f06_modules=[p for p in sys.modules if p=='f06' or p.startswith(('f06.','triton.experimental.graph_fusion'))],\n            backend='inductor',dynamic=False,fullgraph=False)\n        assert triton.__file__==os.environ['BENCH_STOCK_SITE']+'/triton/__init__.py' and state['compiler']['version']=='3.6.0'\n        assert state['compiler']['lib']==os.environ['BENCH_STOCK_SITE']+'/triton/_C/libtriton.so'\n        assert state['compiler']['backend_sha256']==os.environ['BENCH_XPU_COMPILER']\n        assert not state['compiler']['overlay_modules'] and not os.environ.get('LD_PRELOAD')\n        assert not state['compiler']['f06_modules']\n        assert not any(k.startswith('F06_') for k in os.environ)\n    check_backend()\n    assert a.dtype=='float32' and spec['model_name']=='jinaai/jina-reranker-v1-tiny-en'\n    assert hashlib.sha256(json.dumps(state['input_manifest'],sort_keys=True).encode()).hexdigest()==os.environ['BENCH_INPUT_HASH']\n    assert not torch._dynamo.config.suppress_errors\n    state['compiled_measurement']={'kernels_initial':metrics.generated_kernel_count}\n    def observe():\n        ext={}\n        for key in ['TRITON_CACHE_DIR','TORCHINDUCTOR_CACHE_DIR']:\n            if key in os.environ:\n                for p in Path(os.environ[key]).rglob('*'):\n                    if p.is_file():\n                        ext[p.suffix]=ext.get(p.suffix,0)+1\n        state['compiled_measurement'].update(kernels_final=metrics.generated_kernel_count,\n            stats=dict(counters['stats']),inductor=dict(counters['inductor']),cache_extensions=ext)\n    phase('stock_inductor_forward')\n    # Official FlagTree files are unmodified; map Torch CUDA-compat SM86 backend target to actual XPU arch 3.\n    import triton.backends.xpu.compiler as _xpu_compiler\n    _orig_xpu_backend_init = _xpu_compiler.XPUBackend.__init__\n    def _compat_xpu_backend_init(self, target):\n        try:\n            if getattr(target, 'backend', None) == 'cuda' and getattr(target, 'arch', None) == 86:\n                from triton.runtime import driver as _triton_driver\n                actual = _triton_driver.active.get_current_target()\n                if getattr(actual, 'arch', None) == 3 and getattr(actual, 'warp_size', None) == 1:\n                    target = actual\n        except Exception:\n            pass\n        return _orig_xpu_backend_init(self, target)\n    _xpu_compiler.XPUBackend.__init__ = _compat_xpu_backend_init\n    state['harness_compat'] = dict(cc_override=None, backend_target_remap_86_to_3=True, official_flagtree_unmodified=True)\n    try:\n        import hydrax.xaccelerator.stateful as _hydra_stateful\n        import torch._subclasses.fake_tensor as _fake_tensor\n        _orig_del_state = _hydra_stateful._del_state\n        def _safe_del_state(t):\n            return None\n        _hydra_stateful._del_state = _safe_del_state\n        state['harness_compat']['hydrax_del_state_safe'] = True\n    except Exception as _e:\n        state['harness_compat']['hydrax_del_state_error'] = repr(_e)\n    try:\n        call=torch.compile(adapter.forward,backend='inductor',dynamic=False,fullgraph=False)\n        raw=call(inputs)\n        torch.cuda.synchronize()\n        state['compiled_measurement']['returned_and_synchronized']=True\n        phase('stock_inductor_features')\n        actual=features(raw)\n        torch.cuda.synchronize()\n    finally:\n        observe()\n        save()\n    check_backend()\n    state['numerical_validation']=dict(tensors=[],reference='P800 eager FP32 features, same input',atol=0.0003,rtol=0.0003,passed=False)\n    phase('stock_inductor_compare')\n    compare(actual,gold,dtype_check=True)\n    state['numerical_validation']['passed']=True\n    state['state']='passed' if metrics.generated_kernel_count>state['compiled_measurement']['kernels_initial'] else 'returned_without_proven_codegen'\n    state['phase']='done'\n    save()\n"
template=(prior/'model_probe.py').read_text()
template=template.replace("'sentence-transformers','f06-p800'","'sentence-transformers'").replace("state['versions']['f06-p800'] in (","state['versions'].get('f06-p800') in (")
assert sha(prior/'model_probe.py')==files['model_probe.py']
mark="    execution_mode = os.environ.get('F06_MODEL_EXECUTION', 'inductor')"
endmark='\nexcept BaseException as exc:\n'
assert template.count(mark)==1 and template.count(endmark)==1
probe=template[:template.index(mark)]+stock_suffix+template[template.rindex(endmark):]
compile(probe,'official_main_probe.py','exec')
echo=digest(probe.encode())
assert payload.count("str(out/'model_probe.py')")==1
payload=payload.replace("str(out/'model_probe.py')","str(out/'official_main_probe.py')")
marker="with (out/'run.log').open('w') as log:"
gen="""import hashlib
template=(out/'model_probe.py').read_text()
assert hashlib.sha256(template.encode()).hexdigest()==%r
template=template.replace("'sentence-transformers','f06-p800'","'sentence-transformers'").replace("state['versions']['f06-p800'] in (","state['versions'].get('f06-p800') in (")
probe=template[:template.index(%r)]+%r+template[template.rindex(%r):]
assert hashlib.sha256(probe.encode()).hexdigest()==%r
(out/'official_main_probe.py').write_text(probe)
for k in list(env):
 if k.startswith('F06_'):env.pop(k)
"""%(files['model_probe.py'],mark,stock_suffix,endmark,echo)
assert payload.count(marker)==1
payload=payload.replace(marker,gen+marker)
compile(payload,'stock-inductor-launch','exec')
van=Path(rd(first/'selected.json')['folder'])
assert rd(first/'reservation-1/release.json')['closed'] and rd(van/'native-after.json')['rc']==0
assert rd(van/'model-result.json')['noc'] is False and rd(van/'model-result.json')['compiler_mapped']
sys.path.insert(0,str(h.b13/'p800'))
import smi_retry
assert smi_retry.query_only(rd(van/'after.json')) and not rd(van/'after-rdev.json')['devices'][0]['owners']

expectedfiles={siteroot+'/triton/_C/libtriton.so':stock,siteroot+'/manifest.json':installed['sha256'],siteroot+'/triton/backends/xpu/compiler.py':installed['compiler'],l['source_bundle_path']:l['source_bundle_sha256'],remote+'/inventory.json':files['inventory.json'],**{remote+'/models/'+st['model'].replace('/','__')+'/'+a['path']:a['sha256']for a in st['checkpoint']['files']}}
verified=rd(next(first.glob('verified-input-*.json')))
assert verified['check']['all_match'] and all(verified['hashes'][n]==value for n,value in expectedfiles.items() if not n.startswith(siteroot))
expectedfiles.update({torchroot+'/'+n:hx for n,hx in torchsrc['matching'].items()})
expectedfiles.update({tools_receipt['path']+'/llvm19/lib/'+n:hx for n,hx in tools_receipt['additions'].items()})
pre_code="import json,sys,os,hashlib,importlib.util,subprocess\nfrom pathlib import Path\nsite,py,init,model,root,bundle=sys.argv[1:7]\ntrial=json.loads(init);inputs=json.loads(sys.argv[7])\ndef data(p):\n h=hashlib.sha256()\n with Path(p).open('rb')as s:\n  for b in iter(lambda:s.read(2**20),b''):h.update(b)\n return h.hexdigest()\nmatches={}\nfor path,sha in inputs.items():\n f=Path(path)\n matches[str(f.name)]=f.is_file() and data(f)==sha\nassert all(matches.values()),[k for k,v in matches.items() if not v]\nenv=dict(os.environ);env.update(trial)\nenv.pop('LD_PRELOAD',None);env.pop('XPU_NUM_CLUSTER',None)\nenv['XPU_VISIBLE_DEVICES']='';env['CUDA_VISIBLE_DEVICES']=''\ncmd=\"\"\"import json,sys,os,importlib.util\nprint(json.dumps(dict(paths=[p for p in sys.path if 'triton' in p or 'validation' in p or 'hsp' in p or p.endswith('site-packages')],sources={n:importlib.util.find_spec(n).origin if importlib.util.find_spec(n) else None for n in ['f06','triton','torch']},loaded=[p for p in sys.modules if p in ['torch','triton','f06']])))\"\"\"\nr=subprocess.run([py,'-B','-c',cmd],cwd=root,env=env,text=True,capture_output=True,timeout=30)\nassert r.returncode==0,r.returncode\nd=json.loads(r.stdout.splitlines()[-1])\nassert d['sources']['triton']==site+'/triton/__init__.py'\nassert not d['sources'].get('f06','') or not d['sources']['f06'].startswith(site+'/')\nprint(json.dumps(dict(files=matches,paths=d,all_match=True,warnings=len(r.stderr))))\n"
def native(folder,name):
 leased()
 m=w.build_machine(c,folder,None)
 val=w.native(m,dict(key=folder.name),name)
 v=rd(folder/(name+'.json'))
 a=v.get('health-progress.json',{})
 good=bool(val and a.get('state')=='passed' and a.get('pci_actual')==a.get('pci_expected')==pci and a.get('device_node')==node and str(a.get('physical_card'))==str(c) and a.get('count')==1 and v.get('health.json',{}).get('state')=='passed')
 print('native',name,good,v.get('rc'),a.get('state'),flush=True)
 if not good:hold(name+'_failed',folder,True)
 return good
map_reader=r"""
from pathlib import Path
import os,sys,json,time,hashlib
d=Path(sys.argv[1]);site=Path(sys.argv[2]);expected=sys.argv[3]
def get(f):
 p=d/f
 return json.loads(p.read_bytes()) if p.is_file() and p.stat().st_size else None
end=get('exit.json')
launcher=get('launcher.json')
mapped=[]
if launcher and not end and sys.argv[4]=='1':
 assert launcher['command'][-1]==str(d)
 proc=Path('/proc')/str(launcher['pid'])
 try:
  if str(d).encode() in (proc/'cmdline').read_bytes():
   names={x.split(maxsplit=5)[-1] for x in (proc/'maps').read_text().splitlines()if '/libtriton.so' in x}
   for name in names:
    f=Path(name);sta=f.stat()
    h=hashlib.sha256()
    with f.open('rb')as stream:
     for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    hits=[x.split(maxsplit=5) for x in (proc/'maps').read_text().splitlines()if x.endswith(' '+name)]
    if hits:
     assert all(int(x[4])==sta.st_ino for x in hits)
     mapped.append(dict(path=name,sha256=h.hexdigest(),matches_expected=bool(h.hexdigest()==expected and f.samefile(site/'triton/_C/libtriton.so')),chunks=len(hits),pid=launcher['pid'],at=time.time()))
 except (FileNotFoundError,ProcessLookupError):pass
stream=d.parent.parent/'validation'/('occupancy-'+d.name+'.jsonl')
kind=None
if stream.is_file():
 lines=stream.read_bytes().split(b'\n')[:-1]
 if lines:kind=json.loads(lines[-1]).get('kind')
print(json.dumps(dict(end=end,launcher=launcher,mapped=mapped,occupancy_kind=kind,time=time.time())))
"""
read_results=r"""
from pathlib import Path
import os,sys,json,zlib,base64,time,hashlib
d=Path(sys.argv[1])
rows={}
for k in ['run.log','launcher.json','status.json','source-sha256.json','exit.json','launcher-error.txt']:
 p=d/k
 if not p.is_file():continue
 data=p.read_bytes()
 rows[k]=dict(value=base64.b64encode(zlib.compress(data,6)).decode(),size=len(data),sha256=hashlib.sha256(data).hexdigest())
print(json.dumps(rows))
"""
def pull(folder,run):
 out=run['out']
 raw=json.loads(personal_py(read_results,out,timeout=45))
 model=folder/'model'
 model.mkdir(exist_ok=True)
 for n,data in raw.items():
  assert n in ['run.log','launcher.json','status.json','source-sha256.json','exit.json','launcher-error.txt']
  b=zlib.decompress(base64.b64decode(data['value']))
  assert len(b)==data['size'] and digest(b)==data['sha256']
  pp=model/n
  if not pp.exists():pp.write_bytes(b)
  if n in ['status.json','run.log']:pack(pp)
  assert sha(pp)==data['sha256']
 save(folder/'download.json',{k:dict(sha256=v['sha256'],size=v['size']) for k,v in raw.items()})
 return {k:rd(model/k)for k in raw if k.endswith('.json')}
def progress(folder,phase,**rest):
 o=dict(at=now(),label=folder.name,ip=w.h,card=c,pci=pci,phase=phase,official_commit=ver,official_installed=stock,comparator=l['label'],**rest)
 w.save(folder/'experiment.json',o)
 print(o,flush=True)
class Transport:
 HOST=w.h
 ROOT=g.parent/'shape-regression-20261115'
 def __init__(self,run,cmd):self.run=run;self.cmd=cmd
 def remote(self,argv,*,sudo,timeout,channel):
  assert sudo and argv[:2]==['python3','-c'] and len(argv)==12
  assert argv[3]==ho.program(ho.sampler) and argv[9]==ho.program(ho.container_writer)
  assert argv[4:9]==[w.cid,self.run['out'],str(c),pci,'600']
  assert argv[10]==l['host_occupancy']['sha256'] and json.loads(argv[-1])==self.cmd
  leased()
  return w.t.remote(argv,sudo=True,timeout=timeout)
def do_once(folder):
 label=folder.name;out=remote+'/runs/'+label
 env=prepareenv(out)
 assert env['PYTHONPATH']==siteroot+':'+torchroot and '/opt/hsp' not in env['PYTHONPATH'] and 'F06_MODEL_EXECUTION' not in env
 assert l['timeout_seconds']==600 and l['host_occupancy']==ho.protocol()
 assert all(not (folder/z).exists()for z in ['launch.json','exit.json','hold.json'])
 progress(folder,'verifying_official_build_and_assets')
 data=json.loads(personal_py(pre_code,siteroot,l['python'],json.dumps(env),st['model'],remote,l['source_bundle_path'],json.dumps(expectedfiles)))
 assert data['all_match'] and not data['paths']['loaded']
 save(folder/'assets.json',data)
 assert personal_py("import pathlib,sys;print(pathlib.Path(sys.argv[1]).exists())",out).strip()=='False'
 capacity(folder)
 gate(folder,'before')
 progress(folder,'native_before')
 if not native(folder,'native-before'):
  progress(folder,'precheck_failed',model_started=False)
  return False
 gate(folder,'post-native')
 run={k:l[k]for k in ['env','python','source_bundle_sha256','source_bundle_path','source_sha256','host_occupancy','owned_supervision_sha256','execution_mode','xpu_sdk','timeout_seconds','container','container_id','host']}
 run.update(host=w.h,container_id=w.cid,card=c,label=label,out=out,pci=pci,env=env,original=l['label'],profiler=None,runtime=dict(runtime=siteroot,native_sha256=stock,site_manifest_sha256=installed['sha256'],compiler_sha256=installed['compiler'],package='FlagTree-official',origin='https://github.com/flagos-ai/FlagTree',commit=ver,tree=installed['tree']),preflight=data)
 cmd=['python','-IBS','-c',payload,remote,json.dumps(env),modelid,'float32','600',l['python'],l['source_bundle_path']]
 run.update(llvm_runtime=tools_receipt,torch_overlay=torchinfo,torch_files=torchsrc,execution_mode='torch_inductor',entry='official_main_probe.py',entry_sha256=echo,f06_enabled=False,trace_preload=False,package_version=ver)
 (folder/'official_main_probe.py').write_text(probe)
 assert sha(folder/'official_main_probe.py')==echo and all(sha(prior/n)==hx for n,hx in files.items() if n!='inventory.json')
 capacity(folder)
 gate(folder,'pre-run')
 leased()
 run.update(launched_at=time.time(),initial_smi=rd(folder/'pre-run.json')['smi'])
 save(g/'launches'/(label+'.json'),run)
 save(folder/'launch.json',dict(at=now(),label=label,root=out,ip=w.h,card=c,pci=pci))
 with (base2/'main-dispatch.json').open('x')as f:json.dump(dict(at=now(),label=label,host=w.h,physical_card=c,stock=stock),f)
 progress(folder,'launching_model')
 try:ho.dispatch(Transport(run,cmd),run,cmd)
 except Exception as ex:
  save(folder/'dispatch-check.json',dict(at=now(),check_once=True,reason=w.brief(ex)))
 progress(folder,'waiting_for_exit')
 limit=time.monotonic()+775
 mapped=[];exitdata=None;receipt=None
 while time.monotonic()<limit:
  try:state=json.loads(personal_py(map_reader,out,siteroot,stock,str(int(not mapped)),timeout=25))
  except Exception:
   time.sleep(3);continue
  if state['mapped'] and not mapped:
   mapped=state['mapped'];save(folder/'loaded.json',mapped)
   print('mapped',mapped,flush=True)
  if state['end']:
   exitdata=state['end']
   if state['occupancy_kind']in ('complete','error'):break
  if not state['launcher'] and (state['occupancy_kind']=='error' or time.time()-run['launched_at']>105):break
  time.sleep(2)
 if not exitdata:
  save(folder/'poll-end.json',state)
  hold('dispatch_or_exit_unverified',folder,True)
  progress(folder,'dispatch_or_exit_unverified')
  return False
 save(folder/'exit.json',exitdata)
 progress(folder,'model_exited',rc=exitdata.get('rc'))
 data=json.loads(personal_py(ho.READ,out,timeout=40))
 captured=bool(data.get('data') and ho.save_observations(folder,run,exitdata,data['data']))
 if (folder/'monitor.jsonl').is_file():pack(folder/'monitor.jsonl')
 results=pull(folder,run)
 if not captured or rd(folder/'host-occupancy-receipt.json')['foreign_observations']:
  hold('occupancy_unverified',folder,True);progress(folder,'occupancy_unverified');return False
 assert exitdata==results['exit.json']
 model=results.get('status.json',{})
 assert not model.get('probe_sha256') or model['probe_sha256']==echo
 log=(folder/'model/run.log').read_text() if (folder/'model/run.log').is_file() else ''
 message=(str(model.get('error',''))+' '+log).lower()
 noc=any(a in message for a in ['noc idle timeout','wait for noc','error set to 721'])
 device=noc or any(a in message for a in ['illegal memory access','device lost','hardware exception','status= 700','device-side assert'])
 summary=dict(commit=ver,models_equal=model.get('checkpoint')==st.get('checkpoint'),state=model.get('state'),phase=model.get('phase'),kind=model.get('failure_kind'),model=model.get('model'),precision=model.get('dtype'),input_matches=model.get('input_manifest')==st['input_manifest'],source_matches=results.get('source-sha256.json')==rd(casepath/'model/source-sha256.json'),compiler_mapped=(len(mapped)==1 and mapped[0]['matches_expected']),noc=noc,device_error=device,rc=exitdata['rc'],occupancy_passed=True)
 save(folder/'model-result.json',summary)
 progress(folder,'checking_after_exit',result=summary)
 gate(folder,'post-run')
 good=native(folder,'native-after')
 if good:gate(folder,'after')
 if good and exitdata['rc']==75 and not device and exitdata.get('resource_deferral'):
  hold('resource_deferral',folder,False)
 elif good and (device or exitdata['rc'] in (124,75)):
  hold('device_event_or_timeout',folder,True)
 progress(folder,'finished',result=summary,native_after_passed=good)
 return good and not device and exitdata['rc'] not in (124,75)
def await_available():
 healthy=0
 for attempt in range(86):
  scope()
  if w.held(c):raise RuntimeError('reserved or occupied in coordinator')
  try:
   cp=json.loads(personal_py(capacity_check,timeout=35))
   snapshot=json.loads(w.t.remote(['python3','-IB','-c',"import json,sys,re,os,time,subprocess\nfrom pathlib import Path\ncard=sys.argv[1];pci=sys.argv[2];cid=sys.argv[3]\nstats=subprocess.check_output(['xpu_smi','-q','-i',card],text=True,timeout=15)\nassert pci[-7:].lower() in stats.lower()\npids=[int(x) for x in re.findall(r'Process ID\\s*:\\s*(\\d+)',stats)]\nassert pids or re.search(r'Processes\\s*:\\s*None',stats)\ncur=subprocess.check_output(['docker','top',cid,'-eo','pid,etime,comm'],text=True,timeout=12)\nin_container={int(t.split()[0]):t.split()[1:] for t in cur.splitlines()[1:] if t.strip() and t.split()[0].isdigit()}\nproc=[]\nfor pid in pids:\n p=Path('/proc')/str(pid)\n try:\n  proc.append(dict(pid=pid,command=(p/'comm').read_text().strip(),in_project=pid in in_container,lifetime=(in_container[pid][0] if pid in in_container else None)))\n except FileNotFoundError:proc.append(dict(pid=pid,exited=True))\nprint(json.dumps(dict(time=time.time(),pci=pci,card=card,processes=proc,mem=[t.strip()[:74]for t in stats.splitlines() if 'Used' in t or 'Utilization ' in t][:4])))",str(c),pci,w.cid],sudo=True,timeout=38))
  except RuntimeError as e:
   if 'Command failed 255' not in str(e):raise
   healthy=0
   save(base2/('transport-'+str(time.time_ns())+'.json'),dict(at=now(),phase='not_launched',reason='SSH unavailable'))
   time.sleep(20)
   continue
  save(base2/('precapacity-'+str(time.time_ns())+'.json'),dict(cp,at=now(),device=snapshot))
  clean=(not snapshot['processes']) and cp['ready'] and cp['sample']['load']<0.85*cp['sample']['cpus']
  healthy=healthy+1 if clean else 0
  print(now(),'observed load',round(cp['sample']['load'],2),'device processes',len(snapshot['processes']),'idle streak',healthy,flush=True)
  if healthy>=2:return
  time.sleep(6 if clean else 23)
 raise RuntimeError('waiting for shared resources expired without dispatch')
def start():
 scope()
 assert rd(base2/'import-nodevice.json')['lib']==siteroot+'/triton/_C/libtriton.so'
 assert not rd(base2/'import-nodevice.json')['bad']
 await_available()
 assert not w.held(c) and not any((base2/k).exists()for k in ('main-dispatch.json','STOP.json','PAUSE','release.request','main-selected.json'))
 assert rd(first/'source-staged.json')['sha256']==l['source_bundle_sha256'] and card_1['sdk_tree']['digest']==l['xpu_sdk']['tree_sha256']
 officialcase.mkdir(exist_ok=False)
 total=None
 for _alloc in range(12):
  total=w.reserve_card(w.h,c)
  if total is not None:break
  w.save(officialcase/'waiting-for-allocation.json',dict(at=now(),host=w.i,card=c,iteration=_alloc))
  time.sleep(8)
 if total is not None:
  busy=[n for n in range(8) if w.inv.locked(w.h,n,'comparison')]
  if len(busy)>3:
   total.close(); total=None
 if total is None:raise RuntimeError('slot already taken')
 def note(state):
  w.save(officialcase/'lease.json',dict(at=now(),ip=w.h,host=w.i,physical_card=c,node=node,pci=pci,pid=os.getpid(),inode=inode,lock=str(lock),fd=total.fileno(),state=state))
 why='safety_guard';folder=None
 try:
  with total:
   assert os.path.samestat(os.fstat(total.fileno()),lock.stat())
   note('verifying');leased()
   gate(officialcase,'acquired')
   time.sleep(2)
   gate(officialcase,'reconfirmed')
   capacity(officialcase)
   with (officialcase/'item.lock').open('a+')as guard:
    fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
    label=modelid+'-float32-'+str(time.time_ns())
    folder=g/'results'/label
    folder.mkdir()
    start_info=dict(at=now(),lease=str(officialcase),label=label,host=w.h,card=c,pci=pci,folder=str(folder),pid=os.getpid())
    save(base2/'main-selected.json',start_info)
    save(officialcase/'item-active.json',start_info)
    note('running')
    try:
     ok=do_once(folder)
    finally:
     os.replace(officialcase/'item-active.json',folder/'item-closed.json')
   if not ok:
    why=rd(officialcase/'STOP.json')['reason'] if (officialcase/'STOP.json').exists() else 'do_once_failed'
    return
   note('finished')
   why='finished_single_upstream_test'
   return
 except BaseException as ex:
  why=type(ex).__name__+' '+str(ex)[:140]
  if (officialcase/'release.request').exists():why='release_requested'
  if folder and os.path.ismount('/run/media/f/f'):
   save(folder/'interruption.json',dict(at=now(),cause=why,location=__import__('traceback').extract_tb(ex.__traceback__)[-1].lineno))
   if (base2/'main-dispatch.json').exists() and not (folder/'native-after.json').exists() and not (officialcase/'STOP.json').exists():hold('official_receipt_incomplete',folder,True)
  raise
 finally:
  if os.path.ismount('/run/media/f/f'):
   save(officialcase/'release.json',dict(at=now(),ip=w.h,pid=os.getpid(),card=c,closed=total.closed,reason=why))
if __name__=='__main__':start()
