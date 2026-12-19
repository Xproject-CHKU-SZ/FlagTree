"""Use the unmodified PR kernels and FP64 recomputation on their actual inputs."""
from fp64 import *
def add_test(out):
 rng=np.random.default_rng(1643)
 # BF16 operands have at most 8 significant bits. Bound the exponent range
 # explicitly so this particular addition has an exact FP32 intermediate.
 def operand(n):
  v=rng.integers(128,256,size=n)*rng.choice([-1,1],n)*np.exp2(rng.integers(-13,-5,size=n))
  return torch.from_numpy(v).bfloat16()
 a=operand(32768)
 b=operand(1024)
 a64=a.double().numpy()
 b64=b.double().numpy()
 ref=(a64.reshape(-1,1024)+b64).reshape(-1)
 ideal=rne(ref)
 require(np.array_equal(ref.astype(np.float32).astype(np.float64),ref),'inexact intermediate')
 require(np.array_equal(ideal,torch.from_numpy(ref).bfloat16().double().numpy()),'rounding rule')
 fn=kernels()._broadcast_add
 q=dict(n=len(ref),seed=1643,operands=[arrhash(a64),arrhash(b64)],cpu64=arrhash(ref),expected=arrhash(ideal),ideal_error=metric(ideal,ref),cases=[])
 for block in (1024,2048,4096,8192):
  buf=torch.full((len(ref)+128,),-1024.,dtype=torch.float32,device='cuda')
  buf2=torch.full_like(buf,-1024.,dtype=torch.bfloat16)
  fn[(len(ref)//block,)](a.cuda(),b.cuda(),buf[64:-64],buf2[64:-64],1024,block,num_warps=4,num_stages=1,is_sdnn=False)
  torch.cuda.synchronize()
  row={'block':block}
  for key,s in (('explicit_cast',buf),('implicit_store',buf2)):
   v=s.cpu().double().numpy()
   y=v[64:-64]
   wrong=np.flatnonzero(y!=ideal)
   guard=int(np.count_nonzero(np.r_[v[:64],v[-64:]]!=-1024.))
   r=dict(wrong=len(wrong),guard_changed=guard,actual=arrhash(y),vs_cpu64=metric(y,ref),vs_rne=metric(y,ideal))
   if len(wrong):
    j=int(wrong[0]);r['first']=dict(index=j,lhs=float(a64[j]),rhs=float(b64[j%1024]),fp64=float(ref[j]),rne=float(ideal[j]),actual=float(y[j]))
   row[key]=r
   if block==1024:np.save(out/(key+'.npy'),y,allow_pickle=False)
  q['cases'].append(row)
 np.savez(out/'operands.npz',a=a64,b=b64,ref=ref,rne=ideal)
 return q
def capture(rec,out):
 rec['addition']=add_test(out)
 rec['edge_sweep']=sweep()
def confirm(rec):
 require(all(not (r['mismatch'] or r['guard_changed'])for r in rec['edge_sweep']['cases']),'sweep or guard failed')
 for row in rec['addition']['cases']:
  for k in ('explicit_cast','implicit_store'):
   require(row[k]['wrong']==row[k]['guard_changed']==0,'additional rounding or guard error')
