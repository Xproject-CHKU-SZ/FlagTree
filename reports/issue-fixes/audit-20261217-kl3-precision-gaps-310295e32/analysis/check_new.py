from trace17 import clang,run
from loc17 import *
import resource
from asm_replay import parse
def lower(p):
 raw=p.read_text()
 s='\n'.join(x for x in raw.splitlines()if not x.startswith(('target ','!','attributes ')))
 s=s.replace('xpu_kernel ','').replace(' addrspace(1)','')
 s=re.sub(r',? !dbg !\d+| #\d+','',s)
 s=re.sub(r'(alloca \[128 x \w+\], align )\d+',r'\g<1>64',s)
 for old,new in [('gm2lm_v3','in'),('lm2gm_v3','out'),('core_id','core_id'),('load_param','load_param'),('mfence.v2','mfence')]:
  s=s.replace('@llvm.xpu.'+old,'@sim_'+new)
 # Simulate full-lane half widening and BF16 word interleave as documented by the lowering.
 for suf,b in [('l',0),('h',16)]:
  s=s.replace('asm "vfp162float_'+suf+'.rn $0, $1", "=&v,v"','@tofloat_'+suf)
  if '@tofloat_'+suf in s:
   mask=', '.join('i32 '+str(b+i)for i in range(16))
   s+='\ndefine <16 x float> @tofloat_'+suf+'(<32 x half> %a){\n %b = shufflevector <32 x half> %a, <32 x half> poison, <16 x i32> <'+mask+'>\n %res = fpext <16 x half> %b to <16 x float>\n ret <16 x float> %res\n}\n'
  tag='@llvm.xpu.vmerge_'+suf+'_hf'
  if tag in s:
   s='\n'.join(l for l in s.splitlines() if not(l.startswith('declare')and tag in l))
   s=s.replace(tag,'@merge_'+suf)
   mask=', '.join('i32 '+str(b+i+j)for i in range(16)for j in (0,32))
   s+='\ndefine <32 x half> @merge_'+suf+'(<32 x half> %a,<32 x half> %b){\n %c = shufflevector <32 x half> %a, <32 x half> %b, <32 x i32> <'+mask+'>\n ret <32 x half> %c\n}\n'
 assert 'llvm.xpu.'not in s and 'asm 'not in s
 return s
def work():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 d=A/'contrast/u26-direct/U26both';rc=rd(d/'receipt.json');summary=[]
 sc=rd(A/'scalar-asm.json')
 assert rc['tree']==rd(A/'plan.json')['checks']['U26both']['tree']
 for r in rd(d/'results.json'):
  f=f"{r['dtype']}-{r['mode']}-{r['scalar']}";src=d/f
  assert all(digest(src/k)==v for k,v in r['files'].items())
  z=dict(signature=f,tree=rc['tree'],lib=rc['lib'],binary=r['binary'],src=str(src))
  if r['mode']<3:
   old=T/'inspect/U26bfix/U26b'/f
   assert r['binary']==digest(old/'target.xpubin')and parse(src)==parse(old)
   linked=[x for x in sc if x['build']=='U26bfix'and x['dtype']==r['dtype']and x['mode_or_width']==r['mode']and x['scalar']==r['scalar']]
   assert len(linked)==6 and all(x['binary']==r['binary']for x in linked)
   z.update(reference=str(old),reused_trace_lengths=[x['valid']for x in linked])
  else:
   target=A/'trace-unmasked'/f;target.mkdir(parents=True,exist_ok=True)
   ll=target/'host.ll';exe=target/'sim'
   write(ll,lower(src/'kernel.ll'))
   run([clang,'-O0','-Wno-override-module','-target','x86_64-unknown-linux-gnu','-c',ll,'-o',target/'host.o'])
   run(['gcc','-O2','-o',exe,target/'host.o',A/'trace_copy.c'])
   result=run([exe,['fp32','fp16','bf16'].index(r['dtype'])]).decode().strip()
   z.update(host_sha=digest(ll),host_ir=str(ll),result=result)
   print(f,result)
  summary.append(z)
 save(A/'unmasked-traces.json',summary)
if __name__=='__main__':work()
