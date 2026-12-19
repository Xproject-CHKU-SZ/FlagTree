"""Compare actual P800 outputs with independently reloaded CPU FP64 references."""
from verify import *
if __name__=='__main__' and sys.flags.no_site:
 sys.path[:]=[p for p in sys.path if p not in ('/opt/runtime','/opt/backend','/opt/extras')]
def offline_cache():
 cache=Path(tempfile.mkdtemp(prefix='local-hub-'))
 for p in (DB/'hub').glob('models--*'):(cache/p.name).symlink_to(p)
 (cache/'version.txt').write_text('1')
 for k in ['TRANSFORMERS_CACHE','HF_HUB_CACHE','HUGGINGFACE_HUB_CACHE']:os.environ[k]=str(cache)
offline_cache()
import numpy as np
import torch
def arrhash(x):return hashlib.sha256(x.tobytes()).hexdigest()
def metric(actual,ref):
 a=np.asarray(actual,dtype=np.float64);b=np.asarray(ref,dtype=np.float64)
 require(a.shape==b.shape and a.size>0 and np.isfinite(a).all() and np.isfinite(b).all(),'invalid inputs to error metric')
 delta=a-b;err=np.abs(delta)
 i=int(err.argmax())
 return dict(n=int(a.size),max_abs=float(err.max()),mae=float(err.mean()),rmse=float(np.sqrt(np.mean(delta**2))),p99_abs=float(np.quantile(err,.99)),bias=float(delta.mean()),relative_l2=float(np.linalg.norm(delta.ravel())/np.linalg.norm(b.ravel())) if b.any() else None,worst=dict(offset=i,actual=float(a.flat[i]),reference=float(b.flat[i])))
def get_inputs(info,model):
 from x_benchmark.pipeline.single_model_runner import build_inputs
 import pyarrow as pa
 def rows(kind):
  f,=(DB/'datasets/mteb___nano_msmarco_retrieval'/kind).glob('*/*/nano_msmarco_retrieval-train.arrow')
  return pa.ipc.open_stream(str(f)).read_all().to_pylist()
 q=rows('queries');c=rows('corpus')
 require((len(q),len(c))==(50,5043),'dataset size')
 docs=[c[i] for i in np.linspace(0,len(c)-1,78,dtype=int)]
 texts=[x['text']for x in q]+[((x['title']or '')+' '+x['text']).strip()for x in docs]
 primary=build_inputs(info,model)
 require(isinstance(primary,list) and all(isinstance(x,str) for x in primary),'unexpected public input')
 return [primary]+[texts[i:i+16] for i in range(0,len(texts),16)]
def blob(p):return np.load(p,allow_pickle=False)
def perform(key,lane,out):
 from x_benchmark.model_info import ModelInfo
 from x_benchmark.models import build_model_adapter
 import transformers,sentence_transformers
 spec=check_data(key)
 cpu=lane=='cpu64'
 if cpu:require('torch_xmlir' not in sys.modules and 'triton' not in sys.modules,'CPU reference must run without plugin')
 device='cpu' if cpu else 'cuda:0'
 dtype=dict(cpu64=torch.float64,fp32=torch.float32,fp16=torch.float16,bf16=torch.bfloat16)[lane]
 torch.manual_seed(1643)
 torch.set_grad_enabled(False)
 info=ModelInfo(model_name=spec['model'],category='文本语义向量模型',packages={'transformers':'4.44.2','sentence-transformers':'3.0.0'},revision=spec['revision'],fp16=None)
 obj=build_model_adapter(info,device)
 obj.load()
 obj.model.eval().requires_grad_(False)
 if lane=='fp16':require(obj.apply_fp16(True)=='OK','float16 unsupported')
 else:obj.model.to(dtype=dtype)
 require(set((p.device.type,p.dtype) for p in obj.model.parameters())=={('cpu' if cpu else 'cuda',dtype)},'wrong execution dtype')
 batches=get_inputs(info,obj)
 values=[]
 tok_hash=hashlib.sha256()
 for i,batch in enumerate(batches):
  toks=obj.model.tokenize(batch)
  for n,x in sorted(toks.items()):
   tok_hash.update(n.encode());tok_hash.update(x.contiguous().cpu().numpy().tobytes())
  y=obj.forward(batch)
  require(y.shape[0]==len(batch) and y.dtype==dtype and y.device.type==('cpu'if cpu else 'cuda'),('unexpected public output',y.shape,y.device,y.dtype,dtype))
  values.append(y.cpu().double().contiguous().numpy())
  print('forward',key,lane,i+1,len(batch),flush=True)
 a=np.concatenate(values)
 require(np.isfinite(a).all(),'nonfinite embeddings')
 data=dict(model=spec['model'],revision=spec['revision'],shape=list(a.shape),inputs=hashlib.sha256(json.dumps(batches,sort_keys=True).encode()).hexdigest(),tokens=tok_hash.hexdigest(),batch_sizes=list(map(len,batches)))
 r=dict(data=data,dtype=str(dtype),device=device,torch=torch.__version__,transformers=transformers.__version__,sentence_transformers=sentence_transformers.__version__,output_sha256=arrhash(a))
 if not cpu:
  ctrl=OUTPUT/(key+'-cpu64')
  ref=blob(ctrl/'values.npy')
  base=load(ctrl/'metrics.json')
  require(base['data']==data and arrhash(ref)==base['output_sha256'],'mismatched FP64 reference')
  r['cpu64']=metric(a,ref)
  if lane=='fp32':
   r['pr_store']=round_values(a,ref,out)
  elif lane=='fp16':
   ref32=blob(OUTPUT/(key+'-fp32')/'values.npy')
   r['post_writeback_vs_p800_fp32']=dict(over=int(np.count_nonzero(np.abs(a-ref32)>.003+.003*np.abs(ref32))),**metric(a,ref32))
 np.save(out/'values.npy',a,allow_pickle=False)
 save(out/'metrics.json',r)
 return r
def rne(x):
 # Exact BF16 round-to-nearest-even for finite FP32 inputs, independently cross-checked below.
 bits=np.ascontiguousarray(x,dtype=np.float32).view(np.uint32)
 return ((bits+np.uint32(0x7fff)+((bits>>16)&1))&0xffff0000).view(np.float32).astype(np.float64)
def round_values(x,ref,out,fn=None):
 if fn is None:fn=kernels()._store_only
 blocks=[store_block(x,ref,out,fn,b)for b in (1024,2048,4096,8192)]
 return dict(inputs=blocks[0]['inputs'],wrong_bits=max(b['wrong_bits']for b in blocks),blocks=blocks)
def store_block(x,ref,out,fn,block):
 original=np.ascontiguousarray(x,dtype=np.float32)
 require(np.array_equal(x,original.astype(np.float64)),'expected exact FP32 values')
 src=torch.from_numpy(original.reshape(-1))
 n=len(src);span=((n+block-1)//block)*block
 padded=torch.zeros(span,dtype=torch.float32)
 padded[:n].copy_(src)
 buf=torch.full((span+128,),-1024.,dtype=torch.bfloat16,device='cuda')
 fn[(span//block,)](padded.cuda(),buf[64:64+span],block,num_warps=4,num_stages=1,is_sdnn=False)
 torch.cuda.synchronize()
 y=buf.cpu()
 require(torch.cat((y[:64],y[64+span:])).eq(-1024.).all().item() and y[64+n:64+span].eq(0.).all().item(),'guard or padding corruption')
 got=y[64:64+n].float().numpy().reshape(original.shape).astype(np.float64)
 ref_same=rne(original)
 require(np.array_equal(ref_same,src.bfloat16().float().numpy().reshape(original.shape)),'oracle mismatch')
 np.save(out/('stored-'+str(block)+'.npy'),got,allow_pickle=False)
 return dict(inputs=arrhash(original),outputs=arrhash(got),block=block,guard_changed=0,stored_vs_cpu64=metric(got,ref),ideal_same_input_vs_cpu64=metric(ref_same,ref),stored_vs_actual_input=metric(got,x),excess_vs_correct_rounding=metric(got,ref_same),wrong_bits=int(np.count_nonzero(got.astype(np.float32).view(np.uint32)!=ref_same.astype(np.float32).view(np.uint32))))
def cpu(key):
 out=OUTPUT/(key+'-cpu64')
 out.mkdir(exist_ok=False,parents=True)
 t=time.time();r=perform(key,'cpu64',out)
 require('torch_xmlir' not in sys.modules and not torch.cuda.is_initialized(),'unexpected device in reference')
 save(out/'result.json',dict(success=True,seconds=time.time()-t,mode=key+'-cpu64',model=r))
 print('CPU FP64',key,r['data'],flush=True)
if __name__=='__main__':cpu(sys.argv[1])
