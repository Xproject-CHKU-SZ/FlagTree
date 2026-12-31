"""Run with the frozen task runner on PYTHONPATH. No benchmark inputs required."""
import copy
from types import SimpleNamespace

from paired_paths import ballot, decide, match, stream, last_challenge
from path_operators import sample_ids


def check():
    route = 'symbolic/row_direct'
    def stream_block(times, vendor):
        rows = [dict(entry='encode', group='g', route=route, shape=[4,20], count=4, digest=str(i),
                     ns=t, vendor_ns=ref, builds=0, tuning=0, instrumented=False,
                     schedule=route, applied=route, calls=1, graph_count=1, inside=0)
                for i,(t,ref) in enumerate(zip(times,vendor))]
        return dict(complete=True, expected=8, public=True, errors=0, baseline=1., score=1.,
                    datasets={'revision': '1'}, metric='score', routes={'g':route}, rows=rows)
    a = stream_block([72]*4+[81]*4, [100]*8)
    b = stream_block([81]*4+[72]*4, [100]*8)
    assert not ballot(a, b, 1.)['g']['reasons']
    clear = ballot(a, a, 1.)['g']
    assert clear['drift'] > .05 and clear['disjoint_win'] and not clear['reasons']
    # Even eight per-input wins cannot exempt overlapping or touching ranges.
    for upper in [100, 108]:
        slow = stream_block([72]*4+[upper]*4, [100]*4+[110]*4)
        vote = ballot(slow, slow, 1.)['g']
        assert vote['wins'] == 8 and not vote['disjoint_win']
        assert 'paired_drift' in vote['reasons']
    assert 'loss_in_one_order' in ballot(a, stream_block([121]*8, [100]*8),1.)['g']['reasons']
    few = stream_block([101, 60, 101, 60, 101, 60, 101, 60], [100]*8)
    assert 'paired_wins' in ballot(few, few, 1.)['g']['reasons']
    rejected = 0
    for path, value in [('score',.95),('datasets',{}),('metric','another'),('expected',1),
                        ('public',False),('complete',False),('baseline',.9),('errors',1),
                        ('routes',{'g':'eager'}),('rows',b['rows'][::-1])]:
        try:
            ballot(a, {**b, path:value},1.)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError(path)
    for k, value in [('ns',0),('vendor_ns',-5),('ns',float('nan')),('tuning',1),('builds',1),
                     ('instrumented',True),('applied','eager'),('shape',(2,4)),('digest','mismatch')]:
        block = copy.deepcopy(b)
        block['rows'][0][k] = value
        try:
            ballot(a, block, 1.)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError(k)
    task = SimpleNamespace(reverse_pairs=True, m={'a100':1.}, write=lambda *x:None, trace=a['rows'])
    task.measure = lambda n,p:b if task.reverse_pairs else a
    info, blocks = match(task, 'test', a['routes'], lambda:None)
    assert blocks == [a,b] and task.reverse_pairs is True
    assert decide([info]) == (a['routes'], a['routes'])
    # A strong entry can survive another entry losing its test. Eager/eager
    # variation must not contribute to the priority. Never remeasure an
    # already tested plan, and never promote an unevaluated proposal.
    weak = dict(routes={'u':'weak','v':'eager'}, candidate_ns=[90,90], vendor_ns=[100,100],
                votes={'u':dict(ns=90,vendor_ns=100,reasons=[]),
                       'v':dict(ns=5,vendor_ns=1000,reasons=[])})
    near = dict(routes={'u':'fast','v':'loss'}, candidate_ns=[85,85], vendor_ns=[100,100],
                votes={'u':dict(ns=60,vendor_ns=100,reasons=[]),
                       'v':dict(ns=110,vendor_ns=100,reasons=['half_loss'])})
    assert decide([weak,near])[0] == weak['routes']
    proposed = last_challenge([weak,near],weak['routes'])
    assert proposed == {'u':'fast','v':'eager'}
    slower = dict(weak, routes=proposed, candidate_ns=[99,99])
    assert last_challenge([weak,near,slower],weak['routes']) is None
    assert decide([weak,near,slower])[0] == weak['routes']
    faster = dict(slower, candidate_ns=[80,80])
    assert decide([weak,near,faster])[0] == proposed
    assert last_challenge([near,weak],near['routes']) is None
    assert last_challenge([weak],weak['routes']) is None
    assert sample_ids(task.trace) == [0]
    assert stream(task.trace) == stream(b['rows'])
    task.measure = lambda n,p:1/0
    try:
        match(task, 'test', a['routes'], lambda:None)
    except ZeroDivisionError:
        assert task.reverse_pairs is True
    else:
        raise AssertionError('Unexpected failure swallowed')
    return dict(rejected=rejected, order='paired', drift='retained', stable='confirmed')


if __name__ == '__main__':
    print(check())
