from pool_more import *
import sem_run,ast,xml.etree.ElementTree as ET
import itertools
def source_test(k):
 test=(broot(k)/'main/third_party/xpu/python/test/unit/language/test_masked_pool_rows.py').read_text()
 assert test==(A/'source/test_masked_pool_rows.py').read_text()
 def astfn(s):return ast.dump(next(x for x in ast.parse(s).body if getattr(x,'name',None)=='_pool2'),include_attributes=False)
 assert astfn(test)==astfn(fixture)
 return test
def collect(k):
 return local(k,'pool-collected',{'test_masked_pool_rows.py':source_test(k)},['-m','pytest','-q','--collect-only'])
def all_shapes(k):
 test=source_test(k) if k in ('u12PoolTest','poolTest')else fixture
 cases=list(itertools.product([13,16,18],[128,32],[True,False],['fp32','fp16','bf16']))
 if k=='M128':cases=[a for a in cases if list(a) not in [[r['width'],r['block'],r['mask'],r['dtype']]for r in rd(A/'contrast/pool-isolate/M128/results.json')]]
 return local(k,'pool-complete',{'probe.py':test,'compile.py':compile2,'plan.json':json.dumps(cases)},['compile.py'])
def cpu():
 k='poolTest'
 s=source_test(k)
 s=s.replace('    if triton.runtime.driver.active.get_current_target().arch != 3:\n        pytest.skip("requires KL3")\n','').replace('.cuda()', '.clone()').replace("device='cuda'","device='cpu'").replace(',\n                               num_warps=8,num_stages=1,is_sdnn=False','')
 assert 'cuda' not in s
 sem_run.ctx.update(T=A,buildroot=broot)
 return sem_run.ctx['local'](k,'pool-interpreter',{'test_masked_pool_rows.py':s},['-m','pytest','-q','--tb=short','--junitxml=suite.xml'])
if __name__=='__main__':
 with ThreadPoolExecutor(3)as ex:
  tasks=[ex.submit(collect,'poolTest'),ex.submit(cpu)]+[ex.submit(all_shapes,k)for k in ['denseOnly','M128','poolTest','u12PoolTest']]
  for j in tasks:
   q=j.result()
   print(q['key'],q['rc'],flush=True)
