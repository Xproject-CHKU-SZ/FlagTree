"""CPU-only contracts for the actual runner. Synthetic latencies are not hardware evidence."""
from collections import Counter
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import ctypes
import torch
from triton.experimental.graph_fusion import _model_inductor as ind
from bucket_policy import actual, group, executed, measured_choice, verified
from bucket_entry import sequence_plan
from joint_graph import Space, Region
from joint_searcher import explore
from reunion_routes import Masked, Bank
from reunion import replay, whole_trials, validate_policy
from length_runner import Task
from reunion import Cache
from model_policy import digest
from ft_runtime import session
from length_runner import fingerprint


def check():
    kinds = ['row']*25 + ['gelu']*12 + ['parallel']*12 + ['delegate']
    visited = set()
    def price(mask):
        visited.add(mask)
        return 1
    explore(Space([Region(kind,(str(i),)) for i,kind in enumerate(kinds)]), price)
    assert {0xfff,0x1ffffff,0x1ffe000fff,0x1ffffff000,0x3ffffffffffff} <= visited
    kinds = ['row']*12 + ['gelu']*6 + ['parallel']*6 + ['delegate']
    visited.clear()
    explore(Space([Region(kind,(str(i),)) for i,kind in enumerate(kinds)]), price)
    assert {0xfc0000,0xfff000,0xf80000} <= visited
    assert group('x',(16,33)) == group('x',(16,48))
    token = actual.set(True)
    assert group('x',(16,33)) != group('x',(16,48))
    actual.reset(token)
    class Net(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.scale = torch.nn.Parameter(torch.ones(1))

        def forward(self, ids, mask, types):
            return ((ids + types)*mask).float().sum(-1)*self.scale
    shapes = [(2,n) for n in (14,15,16,17,22,24)]
    covered = []
    obj = Masked({'forward':shapes})
    def fake(**kw):
        def lower(gm, args, **kwargs):
            covered.append(tuple(next(t for t in args if t.ndim == 2).shape))
            return gm.forward
        return lower
    model = Net().eval()
    with patch.object(ind,'inductor_backend',fake), torch.no_grad():
        f = obj.compile('forward',model,dynamic=True,masked_sequence_buckets=sequence_plan(shapes,8))
        for batch,width in shapes:
            x = torch.arange(batch*width).view(batch,width)
            args = (x,x.clone(),x.clone())
            assert torch.equal(f(*args),model(*args))
        assert obj.count['forward','calls'] == 6 and covered == [(2,16),(2,24)], covered
        x = torch.ones(2,25,dtype=torch.long)
        assert torch.equal(f(x,x,x),model(x,x,x)) and obj.count['forward','calls'] == 6
    flags = []
    class Prof:
        live = False
        def pr32_begin(self):
            self.live = True
        def pr32_end(self, stats, sample):
            self.live = False
        def pr32_count(self):
            return 0
    prof = Prof()
    vendor = SimpleNamespace(forward=lambda x:flags.append(prof.live))
    bank = Bank({'adapter':None,'state':{}},vendor,{},prof)
    with patch.object(torch.cuda,'synchronize',lambda:None),session({}):
        assert not bank.run('forward',[])[1]['instrumented']
        with bank.evidence():
            assert bank.run('forward',[])[1]['instrumented']
        assert not bank.run('forward',[])[1]['instrumented'] and flags == [False,True,False]
    routes = dict(a='bucket14',b='joint/b/1')
    def measure(name, choices):
        rows = []
        for key,r in choices.items():
            ran = int(r!='eager')
            row = dict(route=r,applied=r,cover='b',group=key,digest=key,ns=(80 if key=='a' else 120) if ran else 100,
                       vendor_ns=100,inside=0,graph_count=ran,calls=ran,tuning=0,builds=0,
                       bucket=[2,16],instrumented=False)
            assert executed(row)
            rows.append(row)
        return dict(complete=True, public=True, errors=0, baseline=.6,score=.6,rows=rows,routes=choices,
                    expected=2,score_check={'passed':True},ratio=1.)
    task = SimpleNamespace(measure=measure,write=lambda *x:None,m={'a100':.6})
    controls, report = whole_trials(task, {'a':routes,'b':routes},routes,lambda:None)
    assert len(controls)==1 and report['b']['same_as']=='a'
    choice, _ = measured_choice(controls, .6)
    assert choice == dict(a='bucket14',b='eager')
    assert measured_choice([dict(controls[0],score=.57)], .6)[0] == dict.fromkeys(routes,'eager')
    assert validate_policy(task,routes,lambda:None)[0] == choice
    # Exercise the actual dispatch boundary, including an unpadded shape
    # between two masked calls. No model names are consulted by the runner.
    class Encoder(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.net = Net()
        def forward(self, features):
            x = features['input_ids']
            return {'sentence_embedding':self.net(x, features['attention_mask'],features['token_type_ids'])}
        def encode(self, values):
            x = torch.arange(len(values[0])).repeat(len(values),1)
            return self(dict(input_ids=x,attention_mask=torch.ones_like(x),
                             token_type_ids=torch.zeros_like(x)))['sentence_embedding']
    class EmbeddingModel:
        def __init__(self):
            self.model = Encoder().eval()
        def forward(self, values):
            return self.model.encode(values)
    inputs = [['x'*n]*2 for n in [14,17,16,14]]
    data = {'adapter':EmbeddingModel(), 'state':{}}
    bank = Bank(data,EmbeddingModel(),{},prof)
    bank.masked = Masked({'forward':shapes})
    task = Task.__new__(Task)
    task.bank, task.m, task.counts = bank, {'a100':.6}, Counter(forward=len(inputs))
    task.write = lambda *args:None
    task.public = lambda *args:{'forward':{'comparison':{'contract_passed':True}}}
    def evaluate(label, invoke):
        for values in inputs:
            result = invoke('forward',values)
            assert torch.equal(result,bank.vendor.forward(values))
        return dict(main_score=.6,main_metric='stub',datasets=['stub'])
    task.evaluate = evaluate
    token = actual.set(True)
    try:
        with patch.object(ind,'inductor_backend',fake), torch.no_grad(), session({}), patch.object(torch.cuda,'synchronize',lambda:None):
            task.trace, mixed = [], {}
            for values in inputs:
                width = len(values[0])
                shape = (len(values),width)
                key = group('forward',shape)
                mixed[key] = 'eager' if width==17 else 'bucket14'
                task.trace.append(dict(entry='forward',group=key,shape=shape,count=len(values),digest=fingerprint('forward',values)))
                bank.run('forward',values,mixed)
            trial = task.measure('mixed',mixed)
            assert all(not row['instrumented'] for row in trial['rows'])
            assert [r['route'] for r in trial['rows']] == ['bucket14','eager','bucket14','bucket14']
            assert trial['graph_batches']==3
            proof = replay(task,trial)
            assert not bank.recording and all(row['instrumented'] and 'ns' not in row for row in proof['batches'])
            task.trace[0]['digest']='changed'
            try:
                task.measure('tamper',mixed)
            except ValueError:
                pass
            else:
                raise AssertionError('Input mismatch was accepted')
    finally:
        actual.reset(token)
    with tempfile.TemporaryDirectory() as tmp:
        old = Path(tmp)/'old'
        old.mkdir()
        test = measure('a', choice)
        test.update(public=True, score_check={'passed':True})
        identity = dict(task='stub',timing='clean')
        cache = Cache(old, identity, ['bucket14'], .6)
        record = cache.publish(old,choice,test,test,joint=dict(kernels={},coverage=digest(proof)))
        for kind, value in [('execution',dict(phase='done',length_cache=record)), ('length-result',test),
                            ('coverage',proof), ('eval',dict(main_score=.6,status='Success'))]:
            (old/(kind+'.json')).write_text(json.dumps(value))
        assert cache.load() is None
        with patch.object(cache, 'is_sealed',return_value=True):
            assert cache.load()==record
            assert Cache(old,dict(identity,timing='legacy'),['bucket14'],.6).load() is None
            (old/'coverage.json').write_text('{}')
            assert cache.load() is None
    return dict(anchors=8, shapes=len(shapes), buckets=covered[:2], capture=flags,
                mixed_batches=4, sealed_cache=True, both_zero_emission=True)
