"""Host checks for the assembled F06 runner. No device timings are synthesized."""
import torch

from legacy_routes import reject_or_raise
from reunion import confirmed_hit, shortlist_neighbors, expensive_neighbors
from reunion_routes import Masked, probe_symbolic
from shape_binding import guarded


def traces(shapes, *, specialize, reuse):
    class Net(torch.nn.Module):
        def forward(self, x):
            return x.sin() + 1

    stats = dict(qualified_calls=0, guard_misses=0, probe_s=0.)
    record = dict(calls=0, warm=0, without_graph=0, builds=[], cold=[])
    def lower(gm, examples):
        if len(record['builds']) > 1:
            raise ValueError('Compiler schedule needs another specialization')
        if specialize:
            # Materialize the input extents like a shape-specific backend.
            for arg in examples:
                if isinstance(arg, torch.SymInt):
                    int(arg)
        return gm.forward
    fn = guarded(Net().forward, lower, record, fullgraph=True)
    def run(entry, value, route):
        return fn(value)
    ok = []
    for shape in [*shapes, shapes[0]]:
        x = torch.arange(shape[0]*shape[1], dtype=torch.float32).reshape(shape)
        try:
            y = probe_symbolic(run, 'entry', x, 'route', stats) if reuse else fn(x)
        except Exception as exc:
            reject_or_raise(exc)
            assert specialize and shape != shapes[0]
            assert ('Existing symbolic graph rejected' if reuse else
                    'needs another specialization') in str(exc)
            continue
        assert torch.equal(y, x.sin()+1)
        ok.append(shape)
    assert ok == ([shapes[0]]*2 if specialize else [*shapes, shapes[0]])
    assert len(record['builds']) == (len(shapes) if specialize and not reuse else 1)
    assert stats['guard_misses'] == (len(shapes)-1 if reuse and specialize else 0)
    return dict(backend_entries=len(record['builds']), calls=len(ok), misses=stats['guard_misses'])


def check(shapes=None):
    if shapes is None:
        shapes = [(4,7), (4,11), (3,11), (4,13)]
    timing = [traces(shapes, specialize=s, reuse=u) for s,u in
              [(True,False), (True,True), (False,True)]]
    def fail(*args):
        raise RuntimeError('device lost')
    try:
        probe_symbolic(fail, 'x', None, 'route', dict(qualified_calls=1, probe_s=0.))
    except RuntimeError as exc:
        assert str(exc) == 'device lost'
    else:
        raise AssertionError('Device failure was suppressed')

    winner = 'inductor_p800_subgraph_layout'
    menu = {'inductor_native', 'inductor_p800_tuned', winner}
    gm = torch.fx.symbolic_trace(torch.nn.ReLU())
    x = torch.ones(4, 4)
    choices = []
    def select(g, examples, requested, tol, env, audit, on_device, prepare, *, protect_rounding):
        choices.append((requested, protect_rounding))
        audit.append(dict(state='selected', route=winner, validated_against='reference',
                          compiled_candidates=list(requested)))
        return g.forward
    cold = Masked({})
    def run(obj, arg=x, entry='entry', guard=True):
        return obj.selector(entry, select)(gm, [arg], menu, None, 'env', [], True, None,
                                           protect_rounding=guard)
    run(cold)
    assert len(cold.winners()) == 1
    hot = Masked({}, cold.winners())
    run(hot)
    run(hot, x.t())
    run(hot, x.half())
    run(hot, x[:2])
    run(hot, entry='another')
    run(hot, guard=False)
    run(Masked({}, dict.fromkeys(cold.winners(), 'inductor_native')))
    assert choices == [(menu,True), ({winner},True)] + [(menu,True)]*4 + [(menu,False),(menu,True)]
    assert len(hot.winners()) == 5
    hot.graphs[-1][1]['state'] = 'rejected'
    assert len(hot.winners()) == 4

    # Exercise the actual F06 storage oracle with synthetic host tensors.
    from triton.experimental.graph_fusion import _model_inductor as engine
    def reference(a):
        return a.float()+1.
    reference._f06_storage_reference = lambda a: a+1
    def frame(candidate):
        return engine._SelectGraph({'a':candidate, 'b':lambda a:a+3}, reference,
                   dict(atol=.003,rtol=.003), dict(p800_inputs=True, rejected=[],
                   candidate_regions={'a':[],'b':[]}, environment_key='host'))
    sample = x.half()
    base = Masked({})
    first = frame(lambda a:a+1)
    assert base.storage_selector(engine,'x','base',gm,[sample],first) is first
    key = first.record['bucket_key']
    stored = Masked({}, {key:'a'})
    def result(candidate):
        choice = stored.storage_selector(engine,'x','base',gm,[sample],frame(candidate))
        assert choice.record['reused_menu'] and list(choice.candidates) == ['a']
        with torch.no_grad():
            return choice(sample)
    assert torch.equal(result(lambda a:a+1),sample+1)
    assert stored.winners()[key] == 'a'
    for bad in [lambda a:a-1, lambda a:a.float()+1]:
        try:
            result(bad)
        except RuntimeError as exc:
            assert 'No whole-graph candidate passed' in str(exc)
        else:
            raise AssertionError('Cached selection skipped storage or value validation')
    assert not stored.storage_selector(engine,'x','alternative',gm,[sample],frame(None)).record['reused_menu']

    plans = {'anchor-'+str(i): {'x':n,'y':n} for i,n in enumerate('abcde')}
    plans['common'] = {'x':'a'}
    plans['per-length'] = {'y':'d'}
    plans['anchor-5'] = {'x':'unsampled'}
    report = {'one':dict(shared='common', trials={n:dict(weighted_ns=v) for n,v in
              dict(a=110,b=111,c=176,d=154,e=120,f=105,g=106,common=100).items()}),
              'two':dict(shared='g',trials={'g':dict(weighted_ns=100)})}
    costly = expensive_neighbors(report)
    assert costly == set('abcde')
    plans['anchor-6'] = {'x':'f'}
    log = shortlist_neighbors(plans, {'x':dict(a=1,b=4,c=2,d=3,e=5,f=9),
                                      'y':dict(a=8,b=5,c=7,d=6,e=4)}, costly)
    assert plans['anchor-6'] == {'x':'f'}
    assert plans['neighbor-0'] == {'x':'c','y':'e'} and plans['neighbor-1'] == {'x':'d','y':'b'}
    assert plans['common'] == {'x':'a'} and plans['per-length'] == {'y':'d'}
    assert plans['anchor-5'] == {'x':'unsampled'} and log['y']['retained'] == ['d']

    routes = {'x':'eager'}
    row = dict(ns=20,vendor_ns=21,inside=0,route='eager',group='x',calls=0,builds=0,tuning=0)
    trial = dict(complete=True, public=True, rows=[row], score=.5, baseline=.5,
                 routes=routes, expected=1, errors=[])
    record = dict(used='saved', accepted=True, retry={})
    def verify(previous=routes, evidence=trial, report=record):
        return confirmed_hit(previous, routes, [evidence], {'saved':report}, .5)
    assert verify() == ('saved', trial)
    assert verify(report=dict(record,used='saved-reverse')) == ('saved-reverse',trial)
    assert not verify(previous={'x':'bucket14'})
    assert not verify(report=dict(record,retry=dict(remaining={'x':['paired_drift']})))
    for bad in [dict(complete=False),dict(score=.3),dict(expected=2),dict(public=False),
                dict(errors=['mismatch']),dict(rows=[dict(row, inside=1)])]:
        assert not verify(evidence=dict(trial,**bad))
    return dict(traces=timing, bucket_probes=len(choices), measured_extents=len(log),
                cached_pair_rejections=8, fp16_oracle_rejections=2, device_fault_propagated=True)
