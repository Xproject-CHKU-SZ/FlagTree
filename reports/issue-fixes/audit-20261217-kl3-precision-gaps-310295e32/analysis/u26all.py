from row_plan import *
import difflib
def go():
 pl=rd(A/'plan.json')
 if not(A/'before-u26.json').exists():save(A/'before-u26.json',pl)
 assert gen.git0('rev-parse','HEAD').decode().strip()==rev
 prev=Y/'patches/U26bfix.patch'
 assert digest(prev)==rd(Y/'evidence/builds.json')['U26bfix']['patches'][prev.name]
 write(P/prev.name,prev.read_bytes())
 def delta(s):
  assert s.count('if (!ld || !ld.getMask() ||')==1
  return s.replace('if (!ld || !ld.getMask() ||','if (!ld ||').replace('An identity cast (for example fp32 to fp32) leaves a masked load','An identity cast (for example fp32 to fp32) leaves a local load')
 def diff(a,b,name):
  return f'diff --git a/{name} b/{name}\n'+''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/'+name,'b/'+name))
 code='third_party/xpu/lib/Dialect/TritonXPU/Transforms/TLECoreTiling.cpp'
 src=(T/'builds/U26bfix/main'/code).read_text()
 test='third_party/xpu/test/test_masked_local_load.py'
 s=(T/'builds/U26bfix/main'/test).read_text()
 guarded=(Y/'receipts/pending-fixtures/U26bfix/test_masked_local_load.py').read_text()
 assert s==guarded.replace('    assert torch.equal(src.cpu(), host)\n','')
 t=(A/'source/test_unmasked.py').read_text()
 after=guarded.rstrip()+'\n\n\n'+t[t.index('@triton.jit'):]
 write(P/'U26b-unmasked-delta.patch',diff(src,delta(src),code)+diff(s,after,test))
 obj=gen.plan('U26both',['U26bfix.patch','U26b-unmasked-delta.patch'])
 obj2=gen.plan(None,['U26both.patch'])
 assert obj['tree']==obj2['tree'] and obj['steps'][0]==rd(Y/'evidence/builds.json')['U26bfix']['tree']
 pl['checks']['U26both']=obj2;pl['validation']['U26both']=obj
 pl['patches']={p.name:digest(p)for p in P.glob('*.patch')}
 save(A/'plan.json',pl)
 print(obj)
if __name__=='__main__':go()
