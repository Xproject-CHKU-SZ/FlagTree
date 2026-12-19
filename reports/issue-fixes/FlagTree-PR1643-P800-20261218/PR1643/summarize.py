"""Read saved public tensors directly. Requires only Python 3.9+."""
import csv,hashlib,json,math,sys,struct
from array import array
try:
 from scripts.log_archive import LogPath as Path
except ImportError:
 from pathlib import Path
def load(p):return json.loads(p.read_bytes())
def arr(path):
 raw=path.read_bytes()
 if raw[:8]!=b'\x93NUMPY\x01\x00' or b"'<f8'" not in raw[:118] or sys.byteorder!='little':raise ValueError(path)
 return array('d',raw[10+int.from_bytes(raw[8:10],'little'):])
def need(x):
 if not x:raise ValueError('inputs, run identity, or result failed verification')
def data(p):
 r=load(p/'metrics.json');a=arr(p/'values.npy')
 need(hashlib.sha256(a.tobytes()).hexdigest()==r['output_sha256'])
 return a,r
def metrics(x,y):
 need(len(x)==len(y)>0)
 ae=[abs(a-b)for a,b in zip(x,y)]
 need(all(math.isfinite(v)for v in ae))
 return dict(n=len(ae),mae=math.fsum(ae)/len(ae),rmse=(math.fsum(v*v for v in ae)/len(ae))**.5,max_abs=max(ae),bias=math.fsum(a-b for a,b in zip(x,y))/len(ae))
def csvfile(path,rows):
 with path.open('w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def bits(x):return array('I',array('f',x).tobytes())
def rne(x):return [(v+32767+((v>>16)&1))&0xffff0000 for v in bits(x)]
def dist(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def run(root,out,historical=None):
 out.mkdir(exist_ok=True,parents=True)
 rows=[];pairs=[];changes=[];extra={}
 if historical:
  ctrl=load(historical/'result.json')
  need(ctrl['source']=='6380a8882c7baf29e932801a9e908a67c31c53d0')
 for key in ('bge','mpnet','instructor'):
  ref,meta=data(root/(key+'-cpu64'))
  x32,ref32=data(root/(key+'-fp32'))
  assert len(x32)==138*768
  for lane in ['fp32','fp16','bf16']:
   path=root/(key+'-'+lane)
   result=load(path/'result.json')
   need(result['success'] and result['environment']['head']=='725fa477f915c4fe9fc82a8cdea800d2b28a6fdf')
   z,rec=data(path)
   need(rec['data']==meta['data'])
   stat=metrics(z,ref)
   need(abs(stat['mae']-rec['cpu64']['mae'])<1e-12)
   rows.append(dict(key=key,precision=lane,**stat))
   if lane=='fp16':
    shifted=possible=0
    for actual,y in zip(z,x32):
     tol=.003+.003*abs(y)
     if abs(actual-y)<=tol:continue
     shifted+=1
     # Neighbour midpoints bound every FP32 value which can RNE to this FP16.
     word=struct.unpack('<H',struct.pack('<e',abs(actual)))[0]
     adj=[struct.unpack('<e',struct.pack('<H',w))[0]for w in (max(0,word-1),word+1)]
     radius=max(abs(abs(actual)-v) for v in adj)*.5
     if abs(actual-y)<=tol+radius:possible+=1
    extra[key]=dict(post_writeback_over=shifted,necessarily_outside_if_rne=shifted-possible,ambiguous_if_rne=possible)
  same=hashlib.sha256(array('f',x32).tobytes()).hexdigest()
  need(ref32['pr_store']['inputs']==same)
  if historical:need(ctrl['embeddings'][key]['inputs']==same)
  expected=rne(x32)
  for b in [1024,2048,4096,8192]:
   for kind,f in [('pr1643',root/(key+'-fp32'))]+([('base',historical/key)]if historical else []):
    actual=arr(f/f'stored-{b}.npy')
    incorrect=[j for j,(v,e)in enumerate(zip(bits(actual),expected))if v!=e]
    pairs.append(dict(key=key,block=b,code=kind,wrong_bits=len(incorrect),**metrics(actual,ref)))
    if kind=='pr1643':need(not incorrect)
    for j in incorrect:
     changes.append(dict(key=key,block=b,offset=j,cpu64=ref[j],operand=x32[j],old=actual[j],new=arr(root/(key+'-fp32')/f'stored-{b}.npy')[j]))
 csvfile(out/'embeddings.csv',rows);csvfile(out/'store.csv',pairs)
 if changes:csvfile(out/'changed.csv',changes)
 (out/'half.json').write_text(json.dumps(extra,indent=2)+'\n')
 print('P800 vs CPU FP64 (MAE / RMSE / max absolute error)')
 for r in rows:print(r['key'],r['precision'],'  '.join('%.8g'%r[k]for k in ('mae','rmse','max_abs')))
 print('FP16 vs P800 FP32',extra)
 print('BF16 store errors against RNE',[(p['key'],p['block'],p['code'],p['wrong_bits']) for p in pairs if p['wrong_bits']])
 if (root/'default/result.json').is_file():
  for mode in ['default','fast']:
   v=load(root/mode/'result.json')
   need(v['success'] and v['passed']==(59 if mode=='default' else 9))
   print(mode,v['passed'],'official tests passed')
   for c in v['addition']['cases']:
    for k in ['explicit_cast','implicit_store']:need(c[k]['wrong']==c[k]['guard_changed']==0)
   for c in v['edge_sweep']['cases']:need(c['mismatch']==c['guard_changed']==0)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
