"""Offline program-identity and final-write checks for the existing M124 receipts.
Run from the FlagTree project root. Does not import or launch a device runtime.
"""
import sys,os,json,hashlib,re,subprocess
sys.path.insert(0,'.')
from scripts.log_archive import LogPath as Path
root=Path('/home/f/Documents/FlagTree')
assert root.samefile('.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rd(p):return json.loads(p.read_bytes())
t=root/Path(__file__).resolve().parent.relative_to(root.resolve())
d=t.parent.parent;run=d.parent
hist=rd(d/'historical-input.json')
v=rd(run/'verified-build.json');git=rd(run/'git-proof.json')
orig=root/'review-local/f06-all-models-20261119/results'/hist['label']
jit=Path(rd(d/'main-selected.json')['folder'])
vc=orig/'vendor-code';nov=Path(hist['wrapper']).parent
cpp=Path('third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp')
assert git['fsck_passed'] and not git['git_status'] and git['head']==git['origin_main']==hist['commit']==v['commit']
assert not v['patches'] and v['export_differences']==0
assert sha(run/'FlagTree'/cpp)==sha(run/'xpu-build/main'/cpp)
assert sha(run/'xpu-build/site/triton/_C/libtriton.so')==v['native_sha256']
import struct
def section(elf):
 data=elf.read_bytes()
 assert data[:6]==b'\x7fELF\x01\x01'
 table=struct.unpack_from('<I',data,32)[0];sz,n,strings=struct.unpack_from('<HHH',data,46)
 sects=[struct.unpack_from('<10I',data,table+i*sz) for i in range(n)]
 names=sects[strings][4];results={}
 for head in sects:
  p=names+head[0]
  label=data[p:data.index(b'\0',p)].decode()
  if label.startswith('.text') and head[5]:results[label]=data[head[4]:head[4]+head[5]]
 assert '.text.triton_unk__1' in results,list(results)
 return results['.text.triton_unk__1']
def hsh(buf):return hashlib.sha256(buf).hexdigest()
def binary_data():
 dat={}
 for case in ['historical','direct-full','historic-full','ttir-full','ttxir-full']:
  base=vc if case=='historical' else t/case/'cache'
  elf,=list(base.rglob('*.elf'))if case!='historical'else [base/'triton_unk__1.elf']
  text=section(elf)
  data=elf.with_suffix('.xpubin').read_bytes()
  dat[case]=dict(text_sha256=hsh(text),size=len(text),file=sha(elf),payload=hsh(data),in_payload=text in data)
 return dat

def layout(f):
 s=f.read_text()
 # Same canonical final output layout as M124 verify_official.py. Refuse any new form.
 defs=dict(re.findall(r'^  (%\d+) = (.*)$',s,re.M))
 stores=re.findall(r'^  store (float|<16 x float>) %\d+, ptr (%\d+)',s,re.M)
 first=stores[0][1]
 if len(stores)==2 and all(v=='<16 x float>' for v,p in stores):
  base=first;mode='vector'
  assert defs[stores[1][1]].startswith('getelementptr inbounds i8, ptr '+first+', i32 64,')
  offsets=list(range(0,128,4))
 else:
  assert len(stores)==4 and all(v=='float'for v,p in stores)
  mode='scalar'
  base,index=re.match(r'getelementptr float, ptr (%\d+), i32 (%\d+)',defs[first]).groups()
  step=re.match(r'phi i32 \[ 0, %\d+ \], \[ (%\d+),',defs[index])[1]
  assert re.match(r'add .*i32 '+index+', 1,',defs[step])
  assert 'icmp eq i32 '+step+', 8,' in s
  strides=[0]+[int(re.match('getelementptr i8, ptr '+first+r', i32 (\d+),',defs[p])[1]) for _,p in stores[1:]]
  offsets=[4*k+v for k in range(8)for v in strides]
 assert defs[base].startswith('alloca [32 x float]') and len(offsets)==32
 outside=sum(u<0 or u+4>128 for u in offsets)
 return dict(mode=mode,elements=len(offsets),outside=outside,unique_in_bounds=len(set(offsets)&set(range(0,128,4))),layout_sha256=hsh(json.dumps(offsets).encode()),llvm_hash=sha(f),source_lines=[n for n,l in enumerate(s.splitlines(),1)if re.match(r'^  store (float|<16 x float>) %',l)])

driver=rd(nov/'driver-match.json');snap=rd(vc/'kl-kernel-5.0.21.47/verification.json')['result']
assert snap['kernel']==hist['name'] and snap['fault_pc'] is None and snap['machine_instruction'] is None
assert driver['label']==hist['prior_label'] and driver['variant']['executable_sha256']==snap['text_sha256']==hist['historical_executable']
old=section(vc/'triton_unk__1.elf')
assert old==(vc/'triton_unk__1.text.bin').read_bytes() and hsh(old)==hist['historical_executable']
assert (vc/'triton_unk__1.xpubin').read_bytes()==(nov/'triton_unk__1.xpubin').read_bytes()
stamp=rd(jit/'kernel-identity.json');m=rd(jit/'model/status.json')
assert not stamp['same_text'] and stamp['old']['text_sha256']==hsh(old)
assert m['synced'] and m['returned'] and m['readback'] and m['same_kernel_object']
assert m['xpubin_sha256']==stamp['current_payload']
assert rd(jit/'loaded.json')[0]['sha256']==v['native_sha256']
assert rd(jit/'native-after.json')['rc']==0 and rd(jit/'native-after.json')['health-progress.json']['state']=='passed'
assert rd(orig/'experiment.json')['result']['noc'] and not rd(orig/'experiment.json')['after_passed']
base=binary_data()
assert all(r['in_payload'] for r in base.values())
assert base['historical']['payload']==hist['historical_binary']==stamp['old_payload']
for tag in ['direct-full','historic-full','ttir-full']:
 assert base[tag]['text_sha256']==stamp['new']['text_sha256'] and base[tag]['payload']==stamp['current_payload']
data={}
for k in ['ttir','ttxir','llir','scalar-regression']:
 cases={}
 for label,path,source in [('dec24',t/('repeat-dec-'+k),vc),('nov29',t/('repeat-nov-'+k),nov)]:
  rec=rd(path/'stage.json')
  assert rec['input_sha']==sha(source/('triton_unk__1.'+('ttir' if k=='scalar-regression' else k)))
  assert rec['commit']==v['commit'] and rec['lib']==v['native_sha256'] and rec['offline'] and not rec['launches']
  assert all(sha(path/key)==val for key,val in rec['files'].items())
  tx=section(path/'replayed.elf');img=(path/'replayed.xpubin').read_bytes()
  assert img.count(tx)==1 and img==(t/(k+'-stage')/'replayed.xpubin').read_bytes()
  c=layout(path/'final.target_ll')
  assert c['outside']==(0 if k=='ttir' else 16)
  assert (tx==old)==(k=='llir') and (hsh(img)==hist['historical_binary'])==(k=='llir')
  if k=='ttir':
   assert hsh(img)==stamp['current_payload'] and hsh(tx)==stamp['new']['text_sha256']
  if k=='ttxir':
   assert base['ttxir-full']['text_sha256']==hsh(tx) and base['ttxir-full']['payload']==hsh(img)
  if k=='llir' and label=='dec24':
   assert all((path/('replayed.'+ext)).read_bytes()==(source/('triton_unk__1.'+ext)).read_bytes() for ext in ('elf','xpubin','asm'))
  cases[label]=dict(receipt=str((path/'stage.json').relative_to(t)),layout=c,bytes=len(tx),text_hash=hsh(tx),image_hash=hsh(img),archive_equal=tx==old,options_changed=rec['changes'])
 for prop in ['text_hash','image_hash','archive_equal']:assert cases['dec24'][prop]==cases['nov29'][prop]
 data[k]=cases
assert len({data[k][x]['layout']['layout_sha256']for k in ['ttxir','llir','scalar-regression']for x in ('dec24','nov29')})==1
proof=dict(source=git['source'],commit=v['commit'],cpp=str(cpp),cpp_sha256=sha(run/'FlagTree'/cpp),binary=v['native_sha256'],patches=v['patches'],new_device_runs=0,recorded_exception_pc=None,prior_device_launches=m['launch_attempts'],prior_device_metrics=m['metrics'],prior_no_noc=not rd(jit/'model-result.json')['noc'],prior_after_passed=rd(jit/'experiment.json')['native_after_passed'],historical_task=hist['task'],labels=[hist['prior_label'],hist['label']],current_jit=jit.name,inputs=base,comparison=data,entrypoints={p.name:sha(p)for p in [t/'compile_record.py',t/'verify_stages.py',t/'verify_results.py']})
s=json.dumps(proof,indent=2,ensure_ascii=False)+'\n'
p=t/'verified-results.json'
if p.exists():assert p.read_text()==s
else:p.write_text(s)
print('PASS',v['commit'],[(k,x['dec24']['layout']['outside'],x['dec24']['bytes'],x['dec24']['archive_equal']) for k,x in data.items()])
