"""CPU reference for archived M151 and SDK10, or in an assigned P800 process."""
import torch,json,os
from pathlib import Path
from bool_values import bool_values
dev=os.environ.get("BOOLEAN_TEST_DEVICE","cpu")
rows=[]
def add(**r):
    rows.append(r)
    Path('result.json').write_text(json.dumps(rows))
cases=json.loads(Path('cases.json').read_text())
def byte(t):
    return t.view(torch.uint8).cpu().tolist()
def run(op, left, right, reference, meta):
    a,b=left.to(dev),right.to(dev)
    assert byte(a)==byte(left) and byte(b)==byte(right)
    got=bool_values(a,b,op)
    add(device=dev,**meta,ok=got.dtype==torch.bool and byte(got)==reference,adapted=byte(got))
for r in cases['sdk']:
    a=torch.tensor([True,False,False,True,True,True,False])
    b=torch.full(r['shape'],r['val'],dtype=torch.bool)
    x,y=(b,a)if r['rev']else(a,b)
    ref=byte(torch.logical_xor(x,y))
    assert ref==r['cpu']
    run(torch.logical_xor,x,y,ref,dict(issue='SDK10',prior=r['status'],ref=ref,shape=r['shape'],reverse=r['rev'],value=r['val']))
for r in cases['raw']:
    name,rank=r['case'].rsplit('_',1)
    x=torch.tensor(r['input'],dtype=torch.uint8)
    b=torch.full([7]if int(rank)else[],name=='bitwise_and',dtype=torch.bool)
    op=getattr(torch,name)
    ref=byte(op(b,x.ne(0)))
    def check(a):
        if a is None:return None
        return dict(bytes=a==ref,truth=[int(bool(t))for t in a]==ref)
    if r['status']!='error':
        # Only compare these candidate formulas against the archived results.
        if name=='bitwise_and':
            assert r['eager']==[k&1 for k in r['input']]
        if name=='logical_xor':
            assert r['eager']==ref
        assert r['base']==r['actual']==ref
    run(op,b,x.view(torch.bool),ref,dict(issue='M151',name=name,rank=rank,prior=r['status'],eager=check(r.get('eager')),compiled=check(r.get('base')),ref=ref))
assert len(rows)==22 and all(v['ok']for v in rows)
