from pool_probe import *
import compile_local as cl
origroot=cl.buildroot
def broot(k):
 for p in [A,H]:
  if (p/'builds'/k).exists():return (p/'builds'/k).resolve()
 return origroot(k)
cl.buildroot=mc.buildroot=broot
def extra(k):
 cases=[[w,b,True,t]for t in ['fp16','bf16']for w,b in [(13,128),(18,128),(16,128),(18,32),(13,32)]]
 return local(k,'pool-low',{'probe.py':fixture,'compile.py':compile2,'plan.json':json.dumps(cases)},['compile.py'])
if __name__=='__main__':
 with ThreadPoolExecutor(3)as ex:
  tasks=[ex.submit(execute,k) for k in ['poolAddress','u12Address','M124','M128','rowPairChecked']]+[ex.submit(extra,k)for k in ['base','poolAddress','M197','rowPairChecked']]
  for j in tasks:assert not j.result()['rc']
