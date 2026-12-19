"""Diagnostic only. Captures the worst Instructor batch on original checkpoints."""
from fp64 import *
from x_benchmark.model_info import ModelInfo
from x_benchmark.models import build_model_adapter
import ctypes,gc
record={'runtime':environment(True),'batches':[]}
torch.set_grad_enabled(False)
s=check_data('instructor')
info=ModelInfo(model_name=s['model'],category='文本语义向量模型',packages={'transformers':'4.44.2','sentence-transformers':'3.0.0'},revision=s['revision'],fp16=None)

a=build_model_adapter(info,'cuda:0')
a.load();a.model.eval().requires_grad_(False)
require(a.apply_fp16(True)=='OK','expected fp16')
ctrl=blob(OUTPUT/'instructor-fp32'/'values.npy')
original=blob(OUTPUT/'instructor-fp16'/'values.npy')
oracle=blob(OUTPUT/'instructor-cpu64'/'values.npy')
offset=0;rows=[];before=[];live={}
def get_out(module,args,y):
 live['pre']=y['sentence_embedding'].detach().clone()
def track(n):
 def inspect(module,args,y):
  live[n]=y.detach().abs().max()
 return inspect
a.model[2].register_forward_hook(get_out)
for name,module in a.model.named_modules():
 if name.endswith('.DenseReluDense.wo'):module.register_forward_hook(track(name))
for index,batch in enumerate(get_inputs(info,a)):
 live.clear()
 y=a.forward(batch)
 got=y.cpu().double().numpy()
 stop=offset+len(batch)
 require(np.array_equal(got,original[offset:stop]),'different public FP16 outputs')
 pre=live.pop('pre')
 norm=pre.norm(p=2,dim=1,keepdim=True).clamp_min(1e-12)
 take=np.argsort(np.argsort([-a.model._text_length(x) for x in batch]))
 z=pre.float()/norm.float()
 raw=z.cpu().double().numpy()[take]
 restored=z.half().cpu().double().numpy()[take]
 ref=ctrl[offset:stop]
 tol=.003+.003*np.abs(ref)
 old=np.abs(raw-ref)>tol
 new=np.abs(got-ref)>tol
 hits=[k for k,v in live.items()if not np.isfinite(v.item())]
 r=dict(batch=index,start=offset,end=stop,same_output=True,first_nonfinite_wo=hits[0]if hits else None,nonfinite_wo_count=len(hits),before_over=int(old.sum()),after_over=int(new.sum()),only_after=int(np.count_nonzero(~old&new)),only_before=int(np.count_nonzero(old&~new)),roundtrip_mismatch=int(np.count_nonzero(got!=restored)))
 print(r)
 rows.append(r)
 before.append(raw)
 offset=stop
require(offset==len(ctrl),'missing inputs')
x=np.concatenate(before)
record.update(batches=rows,relative_to_cpu64=metric(x,oracle),relative_to_p800_fp32=metric(x,ctrl),totals={k:sum(r[k]for r in rows)for k in ('before_over','after_over','only_after','only_before','roundtrip_mismatch')})
np.save(OUTPUT/'normalize-fp32.npy',x,allow_pickle=False)
save(OUTPUT/'normalize.json',record)
print(record['totals'])
