from monitor import *
from triton.experimental.graph_fusion._model import compile_model
start(result,save)
init()
import os
from importlib.metadata import version
p=json.load(open('policy.json'))
top=Path(os.environ['BENCH_ROOT'])/'x-benchmark'
conf=top/'assets/eval_config.json'
sys.path[:0]=['/data2/zhaoweiming/eager-missing21-20261204/site',str(top)]
from x_benchmark.eval.runner import run_eval,load_eval_config
from x_benchmark.model_info import ModelInfo
from x_benchmark.models.text_embedding import EmbeddingModel
assert hashlib.sha256(conf.read_bytes()).hexdigest()==p['eval_config_sha256']
assert version('mteb')=='2.23.0'
result.update(policy={k:p[k] for k in ('batch','model','revision','eval_config_sha256','a100_commit')},mteb=version('mteb'))
class Enough(BaseException):pass
adapter=EmbeddingModel(ModelInfo(p['model'],'文本语义向量模型',revision=p['revision']),'cuda:0')
ref,_,_=setup('cuda',torch.float32)
adapter.model=setup('cuda',torch.float32)[0].model
inputs={}
def grab(*batch):
    key='x'.join(str(x)for x in batch[0].shape)
    if key not in inputs:inputs[key]=tuple(x.clone()for x in batch)
    if len(inputs)>=8:raise Enough()
    return ref(*batch)
adapter.model.forward=raw_input(None,grab)
try:run_eval(adapter,load_eval_config(conf),Path(os.environ['BENCH_OUT'])/'early.json','cuda:0')
except Enough:pass
if job_name.endswith('short'):inputs=dict(list(inputs.items())[:4])
sc=mod('model_schedule')
benchmark=sc._row_host_bench
def time_and_check(tuner,launcher,*args,**kw):
    tm=benchmark(tuner,launcher,*args,**kw)
    if len(args)==6 and args[0].ndim==3 and args[1].dtype==torch.int64:
        x,m,a,b=args[:4]
        weights=m.cpu().double().unsqueeze(-1).expand_as(x.cpu())
        num=(x.cpu().double()*weights).sum(1)
        den=weights.sum(1)
        c,d=a.cpu().double(),b.cpu().double()
        diff=(num-c).abs()
        bad=int(((diff>.0003+.0003*num.abs())|(~torch.isfinite(c))).sum())
        wrong=int((den!=d).sum())
        devmask=m.unsqueeze(-1).expand_as(x).float()
        devnum=(x.float()*devmask).sum(1).cpu()
        devden=devmask.sum(1).cpu()
        eagerbad=int(((devnum-c).abs()>.0003+.0003*devnum.abs()).sum())
        dendevbad=int((devden!=d).sum())
        r['tiles'].append(dict(operands=hashes([x,m]),numerator=sig(c),denominator=sig(d),eagerbad=eagerbad,dendevbad=dendevbad,block=launcher.config.kwargs,ms=tm,num=bad,den=wrong,peak=float(diff.max()),max_den=float((den-d).abs().max())))
        if bad or wrong:return tm+1e5
    return tm
audit=[]
model,_,_=setup('cuda',torch.float32)
fn=compile_model(model.eval(),audit=audit)
assert {k:hashes(v)for k,v in inputs.items()}=={'16x18': ['5ab7a4fb6fa0b590ee9acad7e64e9ba9597607b001604f3d2adcbad5a98ae76e', '38abbca2d16adc38e6ddef5f1c98175d39b9d5ea41e38f1b6c1a6275654d3b1b', 'cfc335996cfae29fdf14fd2db7ea853366d350a5d387aa3c322616e81dacd56b'], '16x16': ['b17a0c5a932b5cb79ea9d830845dbc30ae3d238a76e6db234c7be1a3642ad5e1', '6c6f3a7dd5e6d489315c3a78bc06650b16d3950b733a5e1726fbd16fe739cec1', 'e5a00aa9991ac8a5ee3109844d84a55583bd20572ad3ffcd42792f3c36b183ad'], '16x13': ['6a0fa67e60c5f2ceb7f3e261b2e64ce2f58177def07b9fdeaf9a5f58ae33b27e', '1b0d473c6b5e3e420ecbb715583a95ab502ed04d4eae376c71e00785f8103d1c', '755ba9519eb08efb2d4c68ccfee9d69ceb372301b3a701ad6a3ac309ba37edb6'], '2x8': ['37bc28b1c539fdfc000a9b47bba5a1eceb3c1b9a4c4aaa1c5c7d498b85dac260', '3944bb0c10ea443e3dbb18327bf8029dbe364e640a28e325d3f8038bb5278e62', '38723a2e5e8a17aa7950dc008209944e898f69a7bd10a23c839d341e935fd5ca'], '16x151': ['81dbf82b4d9b44c04c1fe754d2d1b3dc41d14d69644d4b68d20302de59bfd8fd', 'c74231c5abb946209973628de8fee71c6196a92f6f8132a8a80eeca0ff16d55e', '146f85d86ef17f585087fab1d363e608ddcf7f613466b900f8c4af8b76e3e330'], '16x119': ['cd89f92526031389a53f508733ec6ee5d501dd41b3d91c4efbab9dab95292a56', 'bbc6cadb3539ee5730dc4d6be46093f183741ab0e7b9ad1efcf504dc219c46f6', '9c116dfabdad1a562bd94cfcd74046d460e4d7e66394b698c5f050ba6604b754'], '16x164': ['4aea1a1c33c3b7471bf3d0fb24b4b3572980f1e9e34080a218565fe26643d8dd', '9d6aca26bbf69ae8096164bc88ae4b888f2ab2a3edfa3b43c474abd8bc7b5477', '9e635f518975d1cfaec0334264395043b7539faab201693bb795de7d24ce929b'], '16x112': ['45f2d49866cc0aabed132c7f5718b00cb28ea968784d63c5726f4860df3a8741', 'aa3fae4c513dc1f92229b0d82779250027d32e867b6d8e00066dccfdbfcf7aab', '90b446c6472fde83a94e15bcef5e4b2ea20522db2c242448f6a825bb2a3f42b1']}
import inspect,sys,traceback,re
def capture(fn,batch,row):
    seen=set()
    traces={}
    sums=[]
    wrappers={}
    issues=[]
    run_code=CachingAutotuner.run.__code__
    fast_code=w._Launch.run.__code__
    tc=torch._ops.OpOverload.__call__.__code__
    def hook(frame,op,value):
        code=frame.f_code
        try:
            if op=='return' and code in (fast_code,run_code):
                obj=frame.f_locals.get('self')
                tuner=obj.tuner if code is fast_code else obj
                if not tuner.launchers:return
                launcher=tuner.launchers[0]
                config=getattr(launcher,'config',None)
                binary=launcher.__globals__.get('bin')
                ff=getattr(tuner,'fn',None)
                name=getattr(ff,'__name__',getattr(binary,'name','?'))
                if name not in traces:
                    source=getattr(ff,'src','') or ''
                    opts=dict(getattr(config,'kwargs',{}))
                    mark=dict(kernel=name,config=opts,warps=getattr(config,'num_warps',None),stages=getattr(config,'num_stages',None),binary=getattr(binary,'name',None),triton_hash=getattr(binary,'hash',None),source_sha=hashlib.sha256(source.encode()).hexdigest(),num_sums=source.count('tl.sum('),lines=[s.strip()[:280] for s in source.splitlines() if 'numel =' in s or 'tl.sum(' in s or 'XBLOCK' in s and 'def 'in s][:12],transports={},signature=str(getattr(tuner,'triton_meta',{}).get('signature'))[:550])
                    if 'sum' in name or 'tl.sum(' in source:
                        mark['source']=source
                        art=getattr(binary,'asm',{})
                        mark['artifacts']={k:dict(sha256=hashlib.sha256(v if isinstance(v,bytes)else str(v).encode()).hexdigest(),size=len(v)) for k,v in art.items() if k in ('ttir','xpubin','elf','ttxir')}
                    traces[name]=mark
                key='wrapper' if code is fast_code else 'tuner'
                r=traces[name]['transports'];r[key]=r.get(key,0)+1
            elif op=='call' and code is tc:
                obj=frame.f_locals['self']
                if obj._schema.name=='aten::sum':
                    a=frame.f_locals.get('args',())
                    sums.append(dict(op=str(obj),shape=list(a[0].shape) if a else [],args=str(a[1:])[:120],caller=frame.f_back.f_code.co_filename,line=frame.f_back.f_lineno))
            elif op=='call' and code.co_name=='call' and code.co_filename.endswith('.py') and code.co_filename not in seen:
                f=Path(code.co_filename)
                seen.add(code.co_filename)
                if f.is_file() and f.is_relative_to(Path(os.environ['TORCHINDUCTOR_CACHE_DIR'])):
                    txt=f.read_text()
                    wrappers[f.name]=dict(hash=hashlib.sha256(txt.encode()).hexdigest(),calls=[l.strip()[:330] for l in txt.splitlines() if '.run(' in l or 'aten.sum.'in l or 'torch.sum('in l or '.sum('in l and 'tl.sum('not in l])
        except Exception as e:
            if len(issues)<3:issues.append(str(e)[:180])
    prev=sys.getprofile()
    try:
        sys.setprofile(hook)
        value=fn(*batch)
    finally:sys.setprofile(prev)
    torch.cuda.synchronize()
    row['selected']=dict(calls=list(traces.values()),native_sums=sums,wrappers=wrappers,errors=issues)
    return value


for key,batch in inputs.items():
    if key not in ('16x151','16x119','16x164','16x112'):continue
    r=dict(eager_fp32=sig(ref(*batch)),case=key,status='start',tiles=[],input=hashes(batch))
    result['rows'].append(r);save()
    try:
        with patch.object(sc,'_row_host_bench',time_and_check):
            y=fn(*batch)
        r['metrics']=compare(y,ref(*batch),torch.float32)
        r['first_sha']=sig(y)
        checked=capture(fn,batch,r)
        r['watch_sha']=sig(checked)
        r['watch_metrics']=compare(checked,ref(*batch),torch.float32)
        assert r['first_sha']==r['watch_sha']
        r['status']='pass'
    except Exception as e:
        r.update(status='error',error=str(e)[:12000],trace=traceback.format_exc()[-5600:])
    r['route']=audit[-1].get('route')
    r['rejected']=[(x.get('route'),str(x.get('error'))[:145])for x in audit[-1].get('rejected',[])]
    save()

