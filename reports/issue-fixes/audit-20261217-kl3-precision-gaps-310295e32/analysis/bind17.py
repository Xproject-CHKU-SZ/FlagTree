"""Local-only binding of the four independent ledgers. No runtime imports from the tested project."""
from loc17 import *
import collect_final as cf
from make_bundles import seal,docs as contents,readzip
import ast
out=R/'audit-20261217-kl3-precision-gaps-310295e32'
zp=R/'FlagTree-P800-20261217-precision-gaps-310295e32.zip'
ev=out/'evidence'
def fmt(x):
 return str(x).upper().replace('TORCH.','').replace('BFLOAT','BF').replace('FLOAT','FP')
def norm(x):
 return {'I1':'BOOL','I8':'INT8','I16':'INT16','I32':'INT32','I64':'INT64'}.get(fmt(x),fmt(x))
def j(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def classify(g,job,test,attrs,orig):
 fn=test.split('::')[-1].split('[')[0]
 par=[t for t in re.findall(r'=(FP[\w]+|BF16|U?INT\d+|BOOL)\b',orig)]
 support='参数'
 category='运行项'
 if job.endswith(('.timing','.paired')):category='计时或混合指标'
 if 'loaded_package'in fn:category='加载冒烟'
 if 'fold_in'in fn:category='IR 检查'
 if g=='U16'and not par:category='接口约束'
 if g=='M202':
  category='解释器及设备存储'
  if job=='extra.M202.exact':
   par=['FP64'if'float64'in test else'FP32','BF16'if'target0'in test else'FP16'];support='源码及节点'
 if g=='D03'and not par or job=='U33':
  category='缓存或发射'
 if g=='U38'and 'nested'in fn:
  par=[fmt(attrs[k])for k in ('left','right')if k in attrs];support='嵌套实参'
 if not par:
  support='固定输入或脚本循环'
  if g in 'M09 M124 M174 M128 M139 U05 F17 U07 U08a U09 U12 U19 U20 U24 U27a N01'.split():par=['FP32']
  if g=='M188'and 'integer_row_dma'in fn:par=['INT64']
  if g=='U13':par=['BF16']
  if g=='U26c':par=['FP16','BF16']if 'large'in job else ['FP16']
  if g=='U26b' and 'original_row_sum'in test:par=['FP16','BF16']
  if g=='D05':
   if 'column_prefix'in fn:par=['INT32']
   elif 'narrow'in fn:par=['INT64']
   elif fn=='test_check':par=['FP32']
  if g=='F24':
   if job in ('U06','U29c'):par=['FP32']
   if job=='sdnn.int':par=['INT64'if'integer_row_dma'in fn else 'BF16']
   if job=='F24':par=['FP32','BF16'];support='混合转换，含源或目的'
  if g=='loops'and 'masked_pool'in fn:
   par=['FP32','INT64'];support='FP32 数值及 INT64 掩码'
   if int(attrs.get('N',0))>32:category='仅预热编译'
  if g=='M197'and 'probe'in test:par=['FP32'];category='写入轨迹'
 if 'test_widened'in test:category='低精度编码扩为 FP32'
 if not par:par=['机制'];support='未指明精度或无算术'
 return list(dict.fromkeys(par)),category,support
def check_orig():
 b=rd(T/'final-check.json')
 for z,f in zip(('precision','ready','followup-pending'),(O,Q,Y)):
  name=f'FlagTree-P800-Issue-PR-20261216-{z}-310295e32.zip';p=R/name
  d=contents(f)
  assert digest(p)==b[name]['sha256']==Path(str(p)+'.sha256').read_text().split()[0] and readzip(p)==d
  sums={x[66:]:x[:64]for x in d.pop('SHA256SUMS').decode().splitlines()}
  assert sums=={k:sha(v) for k,v in d.items()}
 pins=rd(Y/'evidence/source-sha256.json')
 assert all(digest(Path(p))==s for p,s in pins.items())
 for r in docs:assert digest(O/r['稿件'])==r['SHA-256']
 print('checked',len(pins),'underlying files, drafts',len(docs),flush=True)
 return {k:v for k,v in b.items()if k.endswith('.zip')}
def bind():
 main,wide,miss=cf.readall(strict=True)
 assert len(runs)==len(main)+len(wide)==249 and not miss
 assert {x['SHA-256']for x in runs}=={x['sha256'] for x in main+wide}
 hardware=[x for x in runs if x['测试类型']=='实卡']
 for x in rd(O/'evidence/follow-up.json'):
  p=D/x['receipt'];cf.mode_check(x['build'],x['job'],p,x)
  assert digest(p)==x['sha256']and all(digest(p.parent/(n+'.json'))==h for n,h in x['checksums'].items())
  hardware.append(dict(组=x['group'],阶段=x['role'],树标签=x['build'],源码树=x['tree'],作业=x['job'],本轮回执=x['receipt'],实测=x['result'],批次='额外对照',**{'SHA-256':x['sha256']}))
 checks={x['回执 SHA-256']:x for x in tab('evidence/device-checks')+tab('evidence/follow-up')}
 assert len(checks)==len(hardware)==137
 for r in tab('evidence/M158-checks'):
  assert digest(Path(r['回执']))==r['结果摘要']and r['版本']==rev and r['已释放']=='是'
 src={(x['回执'],x['用例']):x for x in pars}
 assert len(src)==len(pars)
 ledger=[];items=[];seen=set();unique={};guards={}
 for row in hardware:
  p=D/row['本轮回执'];q=rd(p);dr=p.parent
  g,job,h,role=row['组'],row['作业'],row['SHA-256'],row['阶段']
  chk=checks[h]
  assert digest(p)==h and q['base']==rev and q['tree']==row['源码树']==chk['源码树']
  assert q['lib']==q['lib_expected']and q['loaded']and q['log']==chk['日志 SHA-256']==digest(dr/'run.log')
  assert all(digest(dr/'inputs'/n)==v for n,v in q['inputs'].items()),p
  assert all(float(chk[k])==2080 for k in ('预检','前检','后检'))
  assert rd(dr/'release.json')['closed']
  if role=='交付补丁':
   assert q['tree']==pr[g]['自身源码树']and all(digest(O/'patches'/k)==v for k,v in q['patches'].items()),g
  runid='R%03d'%(len(ledger)+1)
  ledger.append(dict(实卡ID=runid,组=g,角色=role,批次=row['批次'],作业=job,结果=row['实测'],基线=rev,标签=q['key'],树=q['tree'],补丁摘要=j(q['patches']),实际加载=q['loaded'],库摘要=q['lib'],位码=q['bitcode'],输入摘要=j(q['inputs']),执行文件=q['program'],发射器=q['launcher'],存储开关=q['fp64_setting']or'默认',解释器=q['interpreter']or'未设置',原回执=str(p),**{k:v for k,v in chk.items()if k not in ('树标签','源码树','实测','批次','测试')}))
  for case in q['tests']:
   t=case['name'];a=src.get((h,t),{});raw=q['case_params'].get(t,{})
   if a:
    assert a['结果']==case['outcome'] and a['执行载荷摘要']==q['program']
    seen.add((h,t))
   par=a.get('参数','')
   if not par and 'dtype'in raw:par='dtype='+fmt(raw['dtype'])
   val,kind,basis=classify(g,job,t,raw,par)
   filename=t.split('::')[0];f=dr/'inputs'/filename
   fh=q['inputs'].get(filename,'')
   if fh and a:assert a['用例文件摘要']==fh
   if fh and fh not in guards:
    code=f.read_text()
    guards[fh]=bool(re.search(r'\bguards?\b|sentinel|canary|assert[^\n]*(?:\[:\d+\]|\[-\d+:\]|\[\w+\s*:])',code,re.I))
   # Same tree, code and actual pytest node with matching arguments and mode. Keep every receipt link.
   key=(g,role,q['tree'],q['lib'],q['bitcode'],fh or q['program'],t,j(raw),q['fp64_setting'],q['interpreter'])
   uid='C%05d'%(len(items)+1)
   if key in unique:
    orig=unique[key];assert orig['结果']==case['outcome'],key
    dup=orig['用例ID']
   else:dup='无'
   item=dict(用例ID=uid,实卡ID=runid,组=g,角色=role,树标签=q['key'],作业=job,用例=t,精度=' '.join(val),判读依据=basis,类别=kind,原参数=par or '见原回执',实参=j(raw),结果=case['outcome'],同项首见=dup,保护区线索='同文件有边界或哨兵语句，未逐断言归因'if guards.get(fh)else '未确认',文件摘要=fh or '见实卡ID',回执=h)
   if dup=='无':unique[key]=item
   items.append(item)
 assert len(seen)==len(pars)
 export(ev/'runs-137.csv',ledger);export(ev/'device-nodes.csv',items)
 print('device records',len(items),'repetitions',len(items)-len(unique),Counter(i['组']for i in items if i['同项首见']!='无'))
 return ledger,items
if __name__=='__main__':
 check_orig();bind()
