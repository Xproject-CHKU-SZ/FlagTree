"""Pure receipt cross-check. Never builds or opens a device."""
from loc17 import *
import xml.etree.ElementTree as ET
def validate():
  evidence={}
  def bind(p,expect=True):
    rec=rd(p/'receipt.json')
    assert (rec['rc']==0)==expect and rec['base']==rev and not rec['device'],p
    assert all(digest(p/f)==v for f,v in rec['inputs'].items()),p
    for name,key in [('run.log','log'),('suite.xml','suite.xml'),('results.json','results.json')]:
      if key in rec:assert digest(p/name)==rec[key],p
    evidence[str(p/'receipt.json')]=digest(p/'receipt.json')
    return rec
  def junit(p,n,f=0):
    bind(p,not f)
    t=ET.parse(p/'suite.xml').getroot().find('testsuite')
    assert tuple(map(int,[t.get(k)for k in ('tests','failures','skipped','errors')]))==(n,f,0,0)
    return [x.get('name')for x in t.findall('testcase')]
  def plan(d):
    pl=rd(d/'plan.json')
    assert pl['base']==rev
    for k,h in pl['patches'].items():assert digest(d/'source/patches'/k)==h,k
    return pl['checks']
  hp=plan(H);ap=plan(A)
  w=[];windows={}
  for k in ('rowPairChecked','rowChecked','M124checked','base','vector','M197'):
    fail=6 if k in ('base','vector')else 0
    windows[k]=6-fail
    names=junit(H/'contrast/window'/k,6,fail)
    if fail:assert (H/'contrast/window'/k/'suite.xml').read_text().count('assert sorted(int(delta)')>=6
  junit(H/'contrast/short/rowPairChecked',21)
  for k,rows,old in [('rowChecked',2,'rowExact'),('rowPairChecked',1,'rowAllExact')]:
    d=H/'contrast/lowered'/k
    rc=bind(d)
    assert rc['tree']==hp[k]['tree']
    for s in sorted(d.glob('*-*/target.s')):
      p=s.parent;dt,width=p.name.split('-');width=int(width)
      stride=16 if width==12 else 32
      b=4 if dt=='fp32'else 2
      ll=(p/'kernel.ll').read_text()
      assert 'rowspercore = '+str(rows)+' : i32'in(p/'case.mlir.make_llir.repro.mlir').read_text()
      lengths=re.findall(r'call void @llvm.xpu.(gm2lm|lm2gm).*?i32 (\d+)\)',ll)
      assert lengths==[(op,str(b*width))for op in ['gm2lm','lm2gm']for _ in range(rows)]
      asm=s.read_text();body=asm.rsplit('l_gm2lm',1)[1].split('s_lm2gm',1)[0]
      if rows==1:
        assert 'phi i32 [ 0, %.lr.ph ], [ 64,'in ll and re.search(r'icmp slt i32 %\d+, 144',ll)
        assert sorted(128*pid+core+offset for pid in range(2)for core in range(64)for offset in [0,64] if 128*pid+core+offset<144)==list(range(144))
      base,index,limit=('r4','r28','r23')if rows==1 else ('r5','r27','r10')
      assert f'add.s {base}, {index}, r3'in body and f'addli r3, r3, {2*b}'in body
      assert f'addli {limit}, zero, {stride*b}\n'in asm and f'bneq r3, {limit},'in body
      store=r'store\.h' if b==2 else r'storeli\.w'
      offs=list(map(int,re.findall(store+r' r\d+, (\d+)\('+base+r'\)',body)))
      assert offs==[b*(stride*i+j)for i in range(rows)for j in [0,1]]
      assert sorted(x+i for x in range(0,stride*b,2*b)for i in offs)==list(range(0,stride*b*rows,b))
      prev=T/'contrast/recheck-115/row-lowering'/old/p.name/'target.xpubin'
      assert digest(prev)==digest(p/'target.xpubin')
      w.append(dict(build=k,tree=rc['tree'],shape=p.name,rows_per_core=rows,offsets=offs,lane_step=2*b,logical_DMA_bytes=b*width,prior=old,binary=digest(prev),ir=digest(p/'kernel.ll'),assembly=digest(s),path=str(p)))
  assert len(w)==12
  pt=rd(H/'pitched-binaries.json')
  assert len(pt)==24
  for row in pt:
    dr=f"{row['dtype']}-{row['pitch']}-{row['scalar']}"
    prev=rd(T/'inspect/rowAllExact/M124'/dr/'receipt.json')
    assert row['ok'] and row['base']==rev and row['tree']==hp['rowPairChecked']['tree'] and row['artifacts']['xpubin']==prev['artifacts']['xpubin']
    assert row['lib']==prev['lib'] and row['source']==prev['source']
  for n in ['window-numeric','bias-numeric']:bind(H/'contrast'/n/'rowPairChecked')
  u,v=(rd(H/'contrast'/n/'rowPairChecked/results.json')for n in ['window-numeric','bias-numeric'])
  assert len(u)==6 and len(v)==12 and all(x['guard']and x['unchanged']for x in v)
  assert all(x['finite']and (x['ref_rounding_mismatches']==0 if x['dtype']!='torch.float32'else x['peak_vs_cpu_float32']<2e-7)for x in u)
  assert digest(A/'source/patches/kl3-masked-loads.patch')==digest(O/'patches/kl3-masked-loads.patch')
  bind(A/'contrast/pool-collected/poolTest')
  cases=junit(A/'contrast/pool-interpreter/poolTest',36)
  assert len(set(cases))==36
  pool=[];trace=rd(A/'traces-all.json')
  for r in trace:
    assert digest(Path(r['ir']).parent/'target.xpubin')==r['binary']
    assert digest(Path(r['host_ir']))==r['host_sha']
  for k in ('denseOnly','fiveLoads','poolTest','u12PoolTest'):
    d=A/'contrast/pool-complete'/k;rc=bind(d)
    assert rc['tree']==(pr['M128']['自身源码树']if k=='fiveLoads'else ap[k]['tree'])
    if k=='poolTest':assert rc['inputs']['probe.py']==digest(A/'source/test_masked_pool_rows.py')
    cases0=rd(d/'results.json')
    assert len({(i['width'],i['block'],i['dtype'],i['mask']) for i in cases0})==len(cases0)==36
    for r in cases0:
      path=d/f"{r['width']}-{r['block']}-{int(r['mask'])}-{r['dtype']}"
      assert r['passed'] and all(digest(path/f)==h for f,h in r['files'].items())
      pool.append(dict(label=k,tree=rc['tree'],lib=rc['lib'],path=str(path),**{f:r[f]for f in ('width','block','dtype','mask','binary')}))
    rr=[x for x in trace if x['label']==k]
    assert len(rr)==18 and all(not any(x[t]for t in ('numerator_bad','count_bad','output_guard','mask_tail_reads','output_write_count_error'))for x in rr)
  save(A/'proof.json',dict(base=rev,window_passes_of_6=windows,short=21,window=w,paired_pitched=len(pt),window_numeric=u,bias_numeric=v,pool=pool,pool_nodes=cases,host_replay_unique=len(set(x['host_sha']for x in trace)),receipts=evidence,hardware=0))
  print(windows,len(w),len(pt),len(pool),len(evidence))
if __name__=='__main__':validate()
