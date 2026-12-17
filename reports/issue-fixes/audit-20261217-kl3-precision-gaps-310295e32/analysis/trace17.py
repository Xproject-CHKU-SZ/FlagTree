from loc17 import *
from concurrent.futures import ThreadPoolExecutor
import subprocess,resource
def run(cmd):
 p=subprocess.run([str(x)for x in cmd],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45)
 if p.returncode:raise RuntimeError((cmd[0],p.returncode,p.stderr.decode()[-510:]))
 return p.stdout
clang=T/'builds/rowAllExact/site/triton/backends/xpu/xpu3/bin/clang'
def prepare():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 run(['gcc','-std=gnu11','-fno-strict-aliasing','-O2','-c',A/'trace_pool.c','-o',A/'trace_pool.o'])
def replay(p):
 raw=p.read_text()
 assert set(re.findall(r'@llvm.xpu.([\w.]+)\(',raw))<={'gm2lm_v3','lm2gm_v3','core_id','load_param','mfence.v2','csr_set_sync_group'}
 s='\n'.join(x for x in raw.splitlines()if not x.startswith(('target ','!','attributes ')))
 s=s.replace('xpu_kernel ','').replace(' addrspace(1)','')
 s=re.sub(r',? !dbg !\d+| #\d+','',s)
 for old,new in [('gm2lm_v3','in'),('lm2gm_v3','out'),('core_id','core_id'),('load_param','load_param'),('mfence.v2','mfence'),('csr_set_sync_group','sync')]:
  s=s.replace('@llvm.xpu.'+old,'@sim_'+new)
 assert 'llvm.xpu.'not in s and 'addrspace'not in s
 work=A/'trace'/sha(s.encode())[:24]
 work.mkdir(parents=True,exist_ok=True)
 if not (work/'host.o').exists() or (work/'sim').stat().st_mtime < (A/'trace_pool.o').stat().st_mtime:
  write(work/'host.ll',s+'\n')
  run([clang,'-O0','-Wno-override-module','-target','x86_64-unknown-linux-gnu','-c',work/'host.ll','-o',work/'host.o'])
  run(['gcc','-o',work/'sim',work/'host.o',A/'trace_pool.o'])
 return work
def alltraces():
 prepare()
 idx=[];jobs={}
 for n in ('pool-isolate','pool-low','pool-complete'):
  for rp in sorted((A/'contrast'/n).glob('*/results.json')):
   rc=rd(rp.parent/'receipt.json')
   for case in rd(rp):
    if not case['passed'] or case['block']!=128:continue
    d=rp.parent/('{width}-{block}-{m}-{dtype}'.format(m=int(case['mask']),**case))
    p=d/'kernel.ll'
    assert digest(p)==case['files']['kernel.ll']
    key=case['binary']
    idx.append(dict(label=rp.parent.name,tree=rc['tree'],case=d.name,ir=str(p),binary=key))
    jobs.setdefault(key,p)
 seen={}
 for key,p in jobs.items():
  d=replay(p)
  n,b,m,t=p.parent.name.split('-')
  execargs=[d/'sim',n,b,{'fp32':0,'fp16':1,'bf16':2}[t]]
  r=json.loads(run(execargs))
  seen[key]=dict(**r,host_ir=str(d/'host.ll'),host_sha=digest(d/'host.ll'))
  if t=='fp32'and b=='128':print(p.parent.parent.name,p.parent.name,r['numerator_bad'],r['count_bad'],r['mask_tail_reads'],r['mask_read_offsets'],flush=True)
 for row in idx:row.update(seen[row['binary']])
 save(A/'traces.json',idx)
 print('cases',len(idx),'unique binaries',len(jobs))
if __name__=='__main__':alltraces()
