import torch,json,hashlib,traceback
from pathlib import Path
from bool_values import bool_values
ops=[torch.bitwise_and,torch.bitwise_or,torch.bitwise_xor,torch.logical_and,torch.logical_or,torch.logical_xor]
def adapted(a,b):
    return tuple(bool_values(a,b,op) for op in ops)
def direct(a,b):
    return tuple(op(a,b) for op in ops)
u=torch.arange(256,dtype=torch.uint8)
x=torch.tensor([0,1,2,3,128,254,255],dtype=torch.uint8)
t=torch.ones((),dtype=torch.uint8)
pairs=[('all',u[:,None],u[None,:]),('scalar',t,x),('one',t[None],x),('vector',x,t),('size7',t.expand(7),x),
       ('offset',u[3:253:2],u[2:252:2]),('transpose',u.reshape(16,16).t(),u.reshape(16,16)),('empty',x[:0],t),
       ('bools',t,t),('zeros',u[0],x),('expanded',x[None,:].expand(7,7),x[:,None])]
rows=[]
def add(**r):
    rows.append(r)
    Path('result.json').write_text(json.dumps(rows))
def run(device,kind,func):
    for name,al,bl in pairs:
        a,b=al.to(device),bl.to(device)
        left,right=a.view(torch.bool),b.view(torch.bool)
        before=(a.clone(),b.clone())
        try:
            result=func(left,right)
            for i,(op,y) in enumerate(zip(ops,result,strict=True)):
                # Integer truth table independent of PyTorch's bool implementation.
                f=(al!=0).to(torch.int32);g=(bl!=0).to(torch.int32)
                expected=[f*g,(f+g).clamp_max(1),(f-g).abs()][i%3].to(torch.uint8)
                got=y.view(torch.uint8).cpu()
                mismatches=int(((got!=0).byte()!=expected).sum())
                bytes_diff=int((got!=expected).sum())
                stored=got.tolist() if name in ('scalar','size7','one','zeros')else None
                add(issue='SDK10' if name in ('scalar','one') and op==torch.logical_xor else 'M151',
                    path=kind,op=op.__name__,ok=y.dtype==torch.bool and got.shape==expected.shape and mismatches==0 and bytes_diff==0,
                    sample=name,n=got.numel(),bad_truth=mismatches,bad_bytes=bytes_diff,stored=stored)
            assert torch.equal(before[0],a)and torch.equal(before[1],b)
        except Exception:
            add(issue='M151',path=kind,sample=name,ok=False,error=traceback.format_exc()[-400:])
for label,fn in [('native',direct),('adapted',adapted)]:
    run('cpu',label,fn)
    with torch._dynamo.config.patch(recompile_limit=20):
        run('cpu','compile_'+label,torch.compile(fn,dynamic=True,fullgraph=True))
for dt in (torch.uint8,torch.int32,torch.float16,torch.bfloat16,torch.float32):
    try:bool_values(x.to(dt),x.bool(),torch.bitwise_and)
    except TypeError:add(issue='M151',ok=True,path='mixed_guard',dtype=str(dt))
    else:add(issue='M151',ok=False,path='mixed_guard',dtype=str(dt))
for kind in set(v['path']for v in rows):
    print(kind,sum(1 for v in rows if v['path']==kind and v['ok']),sum(1 for v in rows if v['path']==kind))
