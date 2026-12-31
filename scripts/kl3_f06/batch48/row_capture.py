"""Post-selection measurement only. Never enter the score or the policy table."""
from time import perf_counter_ns as clock
from unittest.mock import patch
from hashlib import sha256
import json,traceback,sys
import torch
import f06_edge_kernel as ek
import f06_joint_cost as cost
from f06_edge_replay import prepare,geometry
from f06_bound_entry import issue
from path_operators import compare
from live_extent import active
from triton.runtime import driver

MAIN="symbolic/f06_ir"
ALT=MAIN+"_alternate"
VENDOR='eager'
sync=torch.cuda.synchronize

def digest(x):
    return sha256(x.detach().cpu().contiguous().numpy().tobytes()).hexdigest()

def rotate(keys,r):
    at=r//2%len(keys)
    seq=list(keys[at:])+list(keys[:at])
    return list(reversed(seq)) if r%2 else seq

def paired(calls,refs):
    # Both neighbours share the same reference measurement. Repeat each
    # route twice within each sweep to record a same-route negative control.
    runs=[]
    for r in range(6):
        seq=[MAIN,VENDOR,ALT] if not r%2 else [ALT,VENDOR,MAIN]
        one=[]
        for name in seq+seq[::-1]:
            sync()
            t=clock()
            v=calls[name]()
            u=clock()
            sync()
            e=clock()
            assert compare(v,refs[name])
            one.append(dict(route=name,call=u-t,wait=e-u))
        runs.append(one)
    return runs

def compare_one(rt,serial,eps,xs,actual,record):
    p,dims,variants=cost.unpack(serial)
    assert p.root=='row' and p.dual and p.dtype=='float32'
    assert active.get() is rt and not torch.is_grad_enabled()
    m,n,k=ek.extent(p,xs,eps,actual[0])
    stream=torch._C._cuda_getCurrentRawStream(actual[0].device.index)
    slot=((serial,eps,actual[0].device,stream,n,k),m)
    chosen,image=rt.edge_variants[slot]
    launch=rt.edge_launches[slot]
    assert launch is not None and launch.image.hash==image and chosen in variants
    assert driver.active.get_current_stream(actual[0].device.index)==stream
    assert chosen in cost.authorized(p,(dims,variants),xs,(m,n,k))
    record.update(dims=(m,n,k),program=p.encode(),inputs=[digest(x) for x in xs],
                  actual=[digest(t)for t in actual],stream=stream,winner=chosen,eps=eps)
    reference=p.evaluate(xs,eps)
    assert len(reference)==len(actual)==2 and torch.equal(reference[1],actual[1])
    tests={}
    codes={}
    record.update(codes=codes)
    for v in cost.vectors(p,m,n):
        st,(rows,groups,whole)=v
        if st!=chosen[0] or not whole:continue
        key=cost.key_of(cost.request(p,m,n,k,eps,v))
        info=cost.CACHE.get(key,{}).get('ir',{})
        # Never exercise an unproven or masked program. Preserve every hard
        # guard, irrespective of the prediction it originally received.
        if not info or info['unknown'] or not info['dma']:continue
        assert not info['sdnn'] and m%rows==0 and n%64==0
        assert info['groups']==groups and groups*info['cores']==64 and info['reductions']==2
        assert any(c*g==64 and w*c==n and g==groups for w,c,g in info['layouts'])
        label='g'+str(groups)
        log=codes[label]=dict(variant=v,profile=key,ir=info['sha'],grid=geometry(p,v,(m,n,k),eps)[0],cores=info['cores'])
        assert v in cost.authorized(p,((m,n,k),(v,)),xs,(m,n,k))
        if v==chosen:
            handle=launch
            log['prequalified']=True
            log['hash']=image
        else:
            start=clock()
            check=ek.verify(p,v,xs,(m,n,k),eps,reference)
            log.update(verification_ns=clock()-start,numerical=check is not None)
            if check is None:continue
            log['hash']=check
            handle=prepare(p,v,xs,(m,n,k),eps,reference,check,log,ek.dispatch)
            if handle is None:continue
            assert log['replay']['guards'] and log['replay']['bitwise']
        assert handle.image.hash==log['hash']
        log['binary']=sha256(handle.image.kernel).hexdigest()
        log['scalars']=handle.scalars
        tests[label]=handle
    pick='g'+str(chosen[1][1])
    assert pick in tests
    record['selected']=pick
    # Reuse exactly the same storage, addresses, execution stream and
    # input operands across prebound runners. Separate the host wrapper.
    bufs=[y.new_full((m+10,n),73.)for y in actual]
    a,b=[x[1:m+1].view_as(y)for x,y in zip(bufs,actual)]
    assert ek.extent(p,xs,eps,a)==(m,n,k)
    def check(y):
        for q in bufs:assert bool((q[:1]==73).all() & (q[m+1:]==73).all())
        delta=(y[0].float()-reference[0].float()).abs()
        assert bool((torch.isfinite(delta)&(delta<=.0003*(1+reference[0].float().abs()))).all())
        assert torch.equal(y[1],reference[1])
        return [digest(x)for x in y],float(delta.max())
    def run(label):
        if label=='bound':return issue(xs,serial,eps)
        if label=='execute':return ek.execute(rt,serial,eps,xs,a)
        if label=='ordinary':
            obj=ek.dispatch(p,chosen,xs,a,b,(m,n,k),eps)
            assert obj.hash==image
        else:
            assert tests[label].launch(xs,a,b,stream,codes[label]['hash'])
        return a,b
    arms=[*tests,'ordinary','execute','bound']
    marks={}
    for label in arms:
        sync()
        y=run(label)
        marks[label]=check(y)
        if label not in tests or label==pick:assert marks[label][0]==record['actual']
    record['outputs']=marks
    measured=record['rows']=[]
    for j in range(2*len(arms)):
        for label in rotate(arms,j):
            assert driver.active.get_current_stream(actual[0].device.index)==stream
            sync()
            begin=clock()
            y=run(label)
            end=clock()
            sync()
            drain=clock()
            measured.append(dict(sweep=j,arm=label,submit=end-begin,wait=drain-end))
    for label in arms:assert check(run(label))==marks[label]
    assert record['inputs']==[digest(x) for x in xs]
    assert record['actual']==[digest(t)for t in actual]
    assert driver.active.get_current_stream(actual[0].device.index)==stream

def capture(entry,digest,shape,calls,refs,write):
    if not {MAIN,ALT,VENDOR}<=calls.keys():return
    name='resource-probe-'+digest+'.json'
    saved=dict(entry=entry,input=digest,shape=shape)
    try:
        assert sys.getprofile() is None and __debug__
        saved['paired']=paired(calls,refs)
        original=ek.execute
        sample=saved['sample']={}
        def intercept(rt,serial,eps,xs,out):
            value=original(rt,serial,eps,xs,out)
            p,_,_=cost.unpack(serial)
            if not sample and p.dual and p.root=='row' and p.dtype=='float32':
                with patch.object(ek,'execute',original):
                    compare_one(rt,serial,eps,xs,value,sample)
            return value
        with patch.object(ek,'execute',intercept):
            value=calls[MAIN]()
        assert compare(value,refs[MAIN]) and ek.execute is original and sys.getprofile() is None
        saved.update(restored=True,equal=True)
        write(name,saved)
    except BaseException:
        write('resource-failure.json',dict(input=digest,detail=traceback.format_exc()[-1750:]))
        raise

