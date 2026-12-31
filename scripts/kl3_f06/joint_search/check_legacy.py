"""CPU regressions for the production policy. No device claims or persistent cache."""
from types import SimpleNamespace
from unittest.mock import patch

import torch
import legacy_routes as lr
import legacy_runner as run
from bucket_policy import executed, verified
from triton.experimental.graph_fusion._p800_guard_combinations import Guard, collect_guards
from triton.experimental.graph_fusion import _model_inductor as ind


def check():
    shape = (16, 31)
    hot = lr.workloads([dict(entry='x',shape=s) for s in [shape]*6+[(16,20)]*4+[(16,44)]*3+[(1,1)]])
    assert hot == {'x':{shape, (16,20)}}
    key = lr.key_for('x',shape,hot)
    name = lr.exact(lr.LAYOUT,shape)
    assert lr.fixed_menu('float32') == (lr.NATIVE,lr.TUNED,lr.LAYOUT)
    assert lr.fixed_menu('float16') == (lr.NATIVE,ind.FP16_ENGINE_ROUTE)
    def event(route,ns=50):
        return dict(group=key,shape=shape,route=route,applied=route,legacy=route,subgraphs=[[0,1],[1,1]],
                    graph_count=2,calls=2,inside=0,tuning=0,builds=0,digest='input',vendor_ns=100,ns=ns)
    assert executed(event(name))
    for diff in [dict(group='x'),dict(shape=(1,31)),dict(calls=1),dict(graph_count=1),dict(subgraphs=[[0,1],[0,1]])]:
        assert not executed(dict(event(name), **diff))
    def guard(n):
        return Guard(dict(geometry=[dict(shape=[n],count=1)],median_us={'auto':1,'global':2}))
    a,b=guard(1),guard(10)
    with collect_guards() as guards:
        for g in (a,b):
            g.observe({'auto':lambda:'a','global':lambda:'g'},'auto')
    bank = lr.LegacyBank(dict(adapter=None,state={'dtype':'float32'}),None,{},None)
    def fn():
        return tuple(g.override()() for g in (a,b))
    bank.routines['x',name] = ({'forward':fn},None,None)
    variants=list(bank.variants('x',name,guards,{}))
    assert len(variants)==2 and [bank.prepare('x',v)[0]['forward']() for v in variants]==[('a','g'),('g','a')]
    assert a.override() is None and b.override() is None
    # Exercise the actual original selector, with two different static sizes,
    # both precisions, and a restored recipe. All times are synthetic.
    tensor = torch.tensor([1.])
    tested = []
    def fake(entry, values, route=None):
        if route is None:
            return tensor, {}
        bank.routines.setdefault((entry,route), ({'forward':fn}, None, None))
        tested.append(route)
        return tensor,dict(event(route,30 if lr.LAYOUT in route or ind.FP16_ENGINE_ROUTE in route else 60),
                           shape=values,group=lr.key_for(entry,values,hot))
    bank.run = fake
    master = SimpleNamespace(x=lambda v:tensor)
    task = SimpleNamespace(bank=bank, data={'native_fp32_adapter':master},phase=lambda x:None)
    with patch.object(lr,'check_public',lambda *args:dict(contract_passed=True,numerical_passed=False)):
        for dt in ('float32','float16'):
            task.m={'dtype':dt}
            for s in hot['x']:
                record={}
                expected=lr.exact(lr.fixed_menu(dt)[-1],s)
                picked=lr.static_forward(task,'x',s,s,record)
                assert picked == expected and record['rounds']==4
                tested.clear()
                assert lr.static_forward(task,'x',s,s,{},picked)==picked and set(tested)=={picked}
        def sample(entry, values, route=None, **kw):
            if route is None or kw.get('observe'):
                return tensor,dict(chunks=[values],shape=values,ns=80)
            return fake(entry,values,route)
        task.context = {'x':(tensor,tensor,shape)}
        task.counts = {'x':1}
        task.trace = []
        task.write = lambda *a:None
        bank.run = sample
        task.m={'dtype':'float32'}
        assert lr.published(task,lambda:None)=={key:name}
        assert len(bank.report['published']['x']['pairs'])==32
        task.trace = [dict(entry='x',shape=shape,group=key)]
        assert not lr.published(task,lambda:None)
        bank.stats['x|'+name] = dict(audit=[dict(selected_subgraph_plan='auto')],
                                      graphs=[dict(fx='abc',cuda=True)])
        saved = lr.bindings(bank,{key:name})
        assert saved[key]['selected']==['auto']
        bank.stats['x|'+name]['audit'][0]['selected_subgraph_plan']='global'
        assert saved!=lr.bindings(bank,{key:name})
        assert lr.bindings(bank,{key:'eager'})=={}
        cache = run.LegacyCache('/tmp/check-legacy',{},.6,task.trace,task.m['dtype'])
        assert set(variants)<=cache.allowed[key] and lr.exact(lr.TUNED,(16,20)) not in cache.allowed[key]
    # Timing regression of the first candidate must re-test the second one.
    other=lr.exact(lr.TUNED,shape)
    plans=run.table([key],{'original':{key:name},'alternate':{key:other}})
    assert list(plans)==['original','alternate']
    def measure(label, plan):
        route = plan[key]
        ns = 105 if label=='trial-0' else (60 if route==other else 50)
        return dict(complete=True,public=True,errors=0,baseline=.6,score=.6,expected=1,
                    rows=[event(route,ns)],routes=plan,score_check={'passed':True},ratio=100/ns)
    task.measure=measure
    label, selected, _=run.choose(task,.6,plans,lambda *a:None,lambda:None)
    assert label=='trial-1' and selected['routes'][key]==other and verified(selected,{key:other},.6)
    assert not verified(dict(selected,score=.57),{key:other},.6)
    try:
        lr.reject_or_raise(ValueError('NoC timeout'))
    except ValueError:
        pass
    else:
        raise AssertionError('Hardware stop was lost')
    assert not torch.cuda.is_initialized()
    return dict(precisions=2, sizes=2, variants=len(variants), replay=4, fallback=label,
                synthetic_pairs=32, changed_schedule_rejected=True, stop=True)
