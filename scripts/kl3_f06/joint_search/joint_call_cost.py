"""Isolate dispatcher overhead on identical complete tensor programs and operands."""
import statistics
from collections import Counter
from contextlib import contextmanager
import copy
from unittest.mock import patch
import torch
from torch.fx import GraphModule
import ft_runtime
from joint_searcher import WholeBank, recipe,inventory
from joint_ft import JointSession
from length_runner import Task, controls, selection_scope, guards, valid, tensors, fingerprint


def vendor(kind,x,w,bias):
    if kind=='linear_gelu':
        return torch.nn.functional.gelu(torch.nn.functional.linear(x,w,bias))
    return ft_runtime.native(kind,x,w,bias)


def call_product(x,w,bias,kind):
    return ft_runtime._current.get().product(kind,x,w,bias)


def direct(module):
    mod=GraphModule(module,copy.deepcopy(module.graph))
    n=0
    for op in mod.graph.nodes:
        if op.target==torch.ops.kl3_f06.product.default:
            op.target=call_product
            n+=1
    if not n:
        raise ValueError('No dispatcher boundaries in captured graph')
    mod.graph.lint()
    mod.recompile()
    return mod,n


def equal(a,b):
    return valid(a,b) and all(torch.equal(l,r)for l,r in zip(tensors(a),tensors(b)))


def execute(m,job,env,data,prof,folder,config,rec,write,phase,check,eager,tol,tp,params):
    bank=WholeBank(data,eager,tol,prof)
    task=Task(m,data,bank,config,folder,write,phase)
    changes,tuning={},{}
    with controls(changes),ft_runtime.session(tuning,counter=prof.pr32_count,factory=JointSession)as owner,selection_scope(),guards():
        base=task.profile()
        groups=inventory(task)
        counts=Counter(t['group']for t in task.trace)
        direct_variants={}
        samples=[]
        for key,items in task.samples.items():
            p=groups[key]
            fam=p.space.families
            first=fam.get('parallel',0) or fam.get('row',0)
            second=first|fam.get('delegate',0)
            if not first or first==second:
                raise ValueError('No paired graph programs')
            phase('compare call boundaries '+key)
            for entry,values in items:
                a=recipe(p.signature,first)
                b=recipe(p.signature,second)
                ref,_=bank.run(entry,values,a)
                selected,_=bank.run(entry,values,b)
                active=bank.last[entry]
                if id(active)not in direct_variants:
                    direct_variants[id(active)]=direct(active.cache[second])
                fast,n=direct_variants[id(active)]
                wrapped=active.cache[second]
                routes=['graph','wrapped_vendor','direct_vendor','wrapped_tuned','direct_tuned']
                obs={k:[]for k in routes}
                def once(k):
                    f=vendor if k.endswith('_vendor') else owner.product
                    mod=fast if k.startswith('direct_') else wrapped
                    with patch.object(owner,'product',f):
                        active.cache[second]=mod
                        try:
                            y,event=bank.run(entry,values,a if k=='graph' else b)
                        finally:
                            active.cache[second]=wrapped
                    if bank.last[entry] is not active or event['calls']!=1 or event['builds'] or event['tuning']:
                        raise ValueError('Unstable device graph')
                    return y,event
                checks={}
                for name in routes:
                    y,_=once(name)
                    checks[name]=equal(y,selected if name.endswith('_tuned') else ref)
                if not all(checks.values()):
                    raise ValueError('Wrapper change altered output '+str(checks))
                for rep in range(10):
                    order=routes[rep%5:]+routes[:rep%5]
                    for name in reversed(order) if rep>=5 else order:
                        _,e=once(name)
                        obs[name].append([e['ns'],e['inside']])
                samples.append(dict(key=key,weight=counts[key]/len(items),input_digest=fingerprint(entry,values),
                    plain=a,delegate=b,wrappers=n,exact=checks,ns=obs,
                    median={k:statistics.median(x[0]for x in v)for k,v in obs.items()}))
                write('call-cost.json',dict(complete=False,samples=samples))
        check()
        if tp!=params(data['adapter']) or tp!=params(eager):
            raise ValueError('Precision changed')
        table={k:sum(t['weight']*t['median'][k]for t in samples)/1e6 for k in routes}
        rec.update(policy='call-cost',status='Success',scope='diagnostic paired calibration only',
                   vendor_score=base['main_score'],cases=len(samples))
        write('call-cost.json',dict(complete=True,samples=samples,weighted_ms=table,scope=rec['scope']))
        write('joint-search.json',bank.report)
        write('flagtree-tuning.json',tuning)
        write('shape-profile.json',bank.stats)
