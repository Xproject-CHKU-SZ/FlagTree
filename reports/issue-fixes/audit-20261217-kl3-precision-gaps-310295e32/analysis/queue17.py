from bind17 import *
import xml.etree.ElementTree as ET
import audit_paths
def qtypes(g,case):
 if 'test_promoted.py' in case:return ['BF16'if 'bf16'in case else 'FP16']
 if 'test_original_row_sum'in case:return ['FP16','BF16']
 if g=='U05':return ['FP16']
 if g in ('U38','U12'):return ['INT32']
 ix=int(re.search(r'(?:dtype|dt)(\d+)',case)[1])
 if g=='M09':return [['INT8','INT16','INT32','INT64'][ix]]
 if 'test_rows_observed.py'in case or g=='M158':return [['FP32','FP16','BF16'][ix]]
 if g=='loops':return [['FP16','BF16'][ix],'INT64']
 return [['FP16','BF16','FP32'][ix]]
def assemble():
 old=rd(Y/'evidence/builds.json')
 q=[];frozen=tab('evidence/pending-tests',Y)
 def add(g,p,k,node,origin):
  r=rd(p/'receipt.json')
  assert r['key']==k and r['base']==rev and r['rc']==0 and not r['device']
  assert all(digest(p/f)==h for f,h in r['inputs'].items())
  if k in old:build=old[k]
  else:
   b=next(x/'builds'/k/'success.json'for x in (A,H,D)if (x/'builds'/k/'success.json').exists())
   build=rd(b)
  assert build['tree']==r['tree'] and build['lib']==r['lib']
  val=qtypes(g,node)
  q.append(dict(序号='P%03d'%(len(q)+1),来源=origin,组=g,精度=' '.join(val),用例=node,树标签=k,树=r['tree'],补丁摘要=j(build['patches']),预期库=r['lib'],输入摘要=j(r['inputs']),收集回执=str(p/'receipt.json'),摘要=digest(p/'receipt.json'),实卡='未启动，原生自检超时',实载库='无发射'))
 for i in frozen:
  d=Y/i['目录']
  assert rd(d/'receipt.json')['tree']==i['源码树']
  add(i['组'],d,i['树标签'],i['用例'],'原115')
 assert len(q)==115 and len({r['收集回执']for r in q})==15
 for g,k,label,n in [('M158','poolTest','pool-collected',36),('M124','rowPairChecked','observed-collect',24),('U26b','U26both','u26-collect',25)]:
  d=A/'contrast'/label/k
  src=(d/'run.log').read_text()
  assert digest(d/'run.log')==rd(d/'receipt.json')['log']
  names=[t.split('/')[-1].strip()for t in src.splitlines()if '.py::test_'in t]
  assert len(set(names))==len(names)==n
  for name in names:
   orig=g=='U26b'and 'test_unmasked_local_load'not in name
   if orig:assert any(x['用例']==name for x in frozen)
   add(g,d,k,name,'原19项新树复验'if orig else '新增场景')
 assert Counter(x['来源']for x in q)==Counter({'原115':115,'原19项新树复验':19,'新增场景':66})
 assert len({(x['树'],x['用例'],x['输入摘要'])for x in q})==200
 export(ev/'waiting.csv',q)
 return q
def proof():
 audit_paths.validate()
 # Bind successful and failed experiments. Abandoned attempts are retained and marked explicitly.
 c=[]
 for p in sorted((A/'contrast').glob('*/*/receipt.json')):
  d=p.parent;r=rd(p)
  assert r['base']==rev and not r['device']
  assert all(digest(d/f)==v for f,v in r['inputs'].items()) and digest(d/'run.log')==r['log']
  for name in ('results.json','suite.xml'):
   if name in r:assert digest(d/name)==r[name]
  t=d.parent.name
  c.append(dict(组=t,构建=r['key'],树=r['tree'],库=r['lib'],返回码=r['rc'],输入=j(r['inputs']),回执=str(p),摘要=digest(p),日志=r['log']))
  if t in ('observed-offline','added-offline','u26-direct'):
   cases=rd(d/'results.json')
   for x in cases:
    if 'file'in x:assert digest(d/x['file'])==x['binary']
   if t=='u26-direct'and d.name=='base' or t=='added-offline'and d.name=='U26bfix':
    assert [z['dtype']for z in cases if 'tt.store'in z.get('error','')]==['fp32']*2
   else:
    assert len(cases)=={'observed-offline':16,'added-offline':18,'u26-direct':24}[t]and all('binary'in x for x in cases)
 export(ev/'local-receipts.csv',c)
 for k,n,f in [('added-interpreter',12,1),('observed-host',8,0)]:
  xml=A/'contrast'/k/'rowPairChecked/suite.xml'
  s=ET.parse(xml).getroot().find('testsuite')
  assert [int(s.get(x)) for x in ('tests','failures','skipped','errors')]==[n,f,0,0]
 s=(A/'contrast/observed-host/rowPairChecked/run.log').read_text()
 assert s.count('vs rounded pre 0')==8 and 'vs rounded eager 7 vs rounded pre 0'in s
 d=A/'contrast/u26-direct/U26both';rc=rd(d/'receipt.json')
 sc=rd(A/'scalar-asm.json');u=rd(A/'unmasked-traces.json')
 assert Counter(x['build']for x in sc)==Counter({'D03':12,'D03D05':12,'U26bfix':108})
 for r in sc:
  p=Path(r['receipt']);rr=rd(p)
  assert digest(p)==r['receipt_sha'] and digest(p.parent/'target.s')==r['assembly']
  assert digest(p.parent/'target.elf')==rr['artifacts']['elf'] and digest(p.parent/'target.xpubin')==rr['artifacts']['xpubin']==r['binary']
  if r['build']!='D03':assert r['input_unchanged'] and not any(r[x]for x in ('wrong','dirty_prefix','dirty_tail','extra_writes','extra_reads','multiple_or_missing'))
 assert len(u)==24
 from asm_replay import parse
 for x in u:
  p=Path(x['src'])
  assert digest(p/'target.xpubin')==x['binary']and x['tree']==rc['tree']
  if 'reference'in x:
   prior=Path(x['reference'])
   assert parse(prior)==parse(p) and digest(prior/'target.xpubin')==x['binary']and len(x['reused_trace_lengths'])==6
  else:assert digest(Path(x['host_ir']))==x['host_sha']and x['result'].startswith('8192 values')
 assert len([x for x in u if 'result'in x])==6
 stop=rd(A/'STOP.json');site=Path(stop['site'])
 status=[rd(p)for p in sorted((A/'recovery').glob('*/*/status-check.json'))]
 assert '85 seconds'in stop['error']and [r['available']for r in status]==[[4],[]]
 assert rd(site/'idle.json')['leased']==[]and rd(site/'under-lease.json')['leased']==[4]and rd(site/'release.json')['closed']
 save(ev/'health.json',dict(checks=status,prior=[str(p/'STOP.json')for p in [Z,T,H]],stop=stop,lease=rd(site/'lease.json'),released=rd(site/'release.json'),after='无，预检超时即停',hardware=0))
 return assemble()
if __name__=='__main__':print(Counter((x['组'],x['来源'])for x in proof()))
