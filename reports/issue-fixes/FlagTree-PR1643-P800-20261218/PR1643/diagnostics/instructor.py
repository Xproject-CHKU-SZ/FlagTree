"""Diagnostic only. Captures the worst Instructor batch on original checkpoints."""
from fp64 import *
from x_benchmark.model_info import ModelInfo
from x_benchmark.models import build_model_adapter
import ctypes,gc
record={'runtime':environment(True),'batches':[]}
torch.set_grad_enabled(False)
s=check_data('instructor')
info=ModelInfo(model_name=s['model'],category='文本语义向量模型',packages={'transformers':'4.44.2','sentence-transformers':'3.0.0'},revision=s['revision'],fp16=None)
def evaluate_layer(lane,idx):
 a=build_model_adapter(info,'cuda:0')
 a.load();a.model.eval().requires_grad_(False)
 if lane=='fp16':require(a.apply_fp16(True)=='OK','fp16')
 else:a.model.float()
 batches=get_inputs(info,a)
 batch=batches[idx]
 data=[];special=[];refs={};hooks=[];output={}
 def on_layer(name):
  def grab(layer,inputs,y):
   if isinstance(y,dict):
    if name=='2':output['pre']=y['sentence_embedding'].detach().clone()
    return
   z=y[0]if isinstance(y,(tuple,list))else y
   if not torch.is_tensor(z) or not z.is_floating_point():return
   z=z.detach()
   mx=float(z.abs().max().item())
   data.append(dict(name=name,maximum=mx if np.isfinite(mx)else str(mx)))
   if isinstance(layer,torch.nn.Linear) and not np.isfinite(mx) and not special:
    v=z.cpu().float().numpy()
    k=np.unravel_index(np.flatnonzero(~np.isfinite(v))[0],v.shape)
    t=inputs[0][k[:-1]].detach().cpu().double().numpy()
    w=layer.weight[k[-1]].detach().cpu().double().numpy()
    value=float(t@w)
    if layer.bias is not None:value+=float(layer.bias[k[-1]].item())
    special.append(dict(name=name,actual=str(v[k]),cpu64=value if np.isfinite(value)else str(value),pos=list(map(int,k)),input=arrhash(t),weight=arrhash(w)))
   if name.endswith('.embed_tokens') or type(layer).__name__=='T5Block':
    refs[name]=z.cpu().float().numpy()
  return grab
 for name,l in a.model.named_modules():
  if type(l).__name__ in ('T5Block','T5LayerFF','T5LayerSelfAttention','Embedding') or isinstance(l,torch.nn.Linear)or name=='2':
   hooks.append(l.register_forward_hook(on_layer(name)))
 y=a.forward(batch)
 torch.cuda.synchronize()
 for h in hooks:h.remove()
 base=blob(OUTPUT/('instructor-'+lane)/'values.npy')
 start=sum(map(len,batches[:idx]))
 end=start+len(batch)
 got=y.cpu().double().numpy()
 require(np.array_equal(got,base[start:end]),'repeat output differs')
 row=dict(same_output=True,lane=lane,start=start,end=end,nonfinite_layers=[x for x in data if isinstance(x['maximum'],str)],special=special,trace=data)
 if lane=='fp16' and 'pre'in output:
  pre=output['pre']
  norm=pre.norm(p=2,dim=1,keepdim=True).clamp_min(1e-12)
  approx=pre.float()/norm.float()
  # SentenceTransformer sorts by length, then restores the original order.
  order=np.argsort([-a.model._text_length(x)for x in batch])
  take=np.argsort(order)
  candidate=approx.half().cpu().float().numpy()[take]
  actual=approx.cpu().float().numpy()[take]
  ref=blob(OUTPUT/'instructor-fp32'/'values.npy')[start:end]
  limit=.003+.003*np.abs(ref)
  row['normalize']=dict(recomputed_before_writeback=metric(actual,ref),roundtrip_mismatch=int(np.count_nonzero(candidate!=got)),before_over=int(np.count_nonzero(np.abs(actual-ref)>limit)),after_over=int(np.count_nonzero(np.abs(got-ref)>limit)))
 del a;gc.collect()
 return row,refs
for idx in (7,):
 a,ref=evaluate_layer('fp32',idx)
 b,test=evaluate_layer('fp16',idx)
 stages=[]
 for n,x in ref.items():
  y=test[n]
  if np.isfinite(y).all() and np.isfinite(x).all():
   stages.append(dict(name=n,rel=float(np.linalg.norm(y-x)/np.linalg.norm(x)),max_abs=float(np.abs(y-x).max())))
 record['batches'].append(dict(reference=a,candidate=b,comparison=stages))
 print('diagnostic',b['special'],b.get('normalize'),stages[-3:])
save(OUTPUT/'instructor-trace.json',record)
