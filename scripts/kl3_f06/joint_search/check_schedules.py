"""CPU-only invariants for importing historical implementations into a dynamic plan."""
from types import SimpleNamespace
from unittest.mock import patch

import torch
import schedule_competition as sc
from bucket_policy import executed, measured_choice
from joint_runner import Policies


def check():
    symbolic,fast,layout=list(sc.plans('float32'))
    assert symbolic.startswith('symbolic/') and fast.startswith('fixed/')
    assert len(list(sc.plans('float16')))==1
    hot={'forward':{(3,37)}}
    shapes=[(3,37),(3,38),(3,49),(1,5)]
    keys=[sc.key_for('forward',s,hot)for s in shapes]
    assert keys[0]!=keys[1]==keys[2] and '/exact-' in keys[0]
    class Mock:
        tol={'atol':.0003,'rtol':.0003}
        problem=''
        def run(self,entry,shape,route=None):
            tensor=torch.zeros(shape)
            if not route:
                return tensor,{}
            if route==symbolic and shape==shapes[-1]:
                if self.problem=='fault':
                    raise ValueError('device lost')
                if self.problem=='precision':
                    tensor.add_(1.)
            return tensor,dict(group=sc.key_for(entry,shape,hot),shape=shape,route=route,
                  applied=route,schedule=route,graph_count=1,inside=0,tuning=0,calls=1,
                  builds=int(self.problem=='build' and route==symbolic and shape==shapes[1]))
    b=Mock()
    b.hot=hot
    b.report={}
    task=SimpleNamespace(bank=b,counts={'forward':5},phase=lambda *_:None,write=lambda *_:None,
        data={'native_fp32_adapter':SimpleNamespace(forward=torch.zeros)},
        warm_inputs=[('forward',shape,('forward',shape))for shape in shapes])
    check_health=lambda:None
    offers=sc.compete(task,'float32',check_health)
    assert set(offers[symbolic])==set(keys)
    assert offers[fast]=={keys[0]:fast} and offers[layout]=={keys[0]:layout}
    base=dict.fromkeys(keys,'eager')
    candidates=sc.controls(offers,base)
    assert len(candidates)==3 and all(p.keys()==base.keys()for p in candidates.values())
    with patch.object(Policies,'is_sealed',return_value=False):
        p=Policies('tmp/task',{},1.0,base,offers)
        p.admit(*candidates.values())
        try:
            p.admit(dict.fromkeys(keys,fast))
        except ValueError:
            pass
        else:
            raise AssertionError('Unverified static shape accepted')
    def measured(routes):
        rows=[]
        for i,(key,shape) in enumerate(zip(keys,shapes)):
            name=routes[key]
            v=dict(group=key,route=name,digest=str(i),builds=0,tuning=0,inside=0,
                   ns=10,vendor_ns=10,calls=0)
            if name!='eager':
                v.update(b.run('forward',shape,name)[1],ns=6 if name==symbolic else 5)
            rows.append(v)
        return dict(routes=routes,rows=rows,baseline=1.,score=1.,complete=True,expected=len(rows),public=True)
    tested=[measured(t)for t in candidates.values()]
    winners,_=measured_choice(tested,1.)
    assert winners[keys[0]]in(fast,layout) and winners[keys[1]]==winners[keys[-1]]==symbolic
    row=tested[1]['rows'][0]
    assert executed(row) and not executed(dict(row,group=keys[1])) and not executed(dict(row,calls=0))
    for cause in ('build','precision'):
        b.problem=cause
        assert set(sc.compete(task,'float32',check_health))=={fast,layout}
    b.problem='fault'
    try:
        sc.compete(task,'float32',check_health)
    except ValueError as exc:
        assert 'device lost' in str(exc)
    else:
        raise AssertionError('Device fault was turned into candidate rejection')
    return True
