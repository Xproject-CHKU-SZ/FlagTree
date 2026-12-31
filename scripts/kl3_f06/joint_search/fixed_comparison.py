"""Compare eligible compiled schedules on the same original request, never a task score."""
import statistics
import time
from joint_searcher import WholeBank,recipe
from joint_ft import JointSession
from length_runner import (controls,session,guards,selection_scope,valid,check_public,VENDOR,
                           reject_or_raise,fingerprint)


def windows(names,n=32):
    if len(set(names))!=len(names) or VENDOR not in names or n<2 or n%2:
        raise ValueError('Distinct candidates, vendor and an even repetition count required')
    for i in range(n):
        q=(i//2)%len(names)
        order=names[q:]+names[:q]
        yield order if i%2==0 else order[::-1]


def summarize(samples):
    base=statistics.median(t['ns'] for t in samples[VENDOR])
    return {k:dict(median_ms=statistics.median(t['ns']for t in rows)/1e6,
                   mean_ms=statistics.mean(t['ns']for t in rows)/1e6,
                   ratio=base/statistics.median(t['ns']for t in rows),
                   launches=statistics.median(t['submits'][0]for t in rows),
                   triton=statistics.median(t['submits'][1]for t in rows))for k,rows in samples.items()}


def stable_candidate(records):
    common=set.intersection(*(set(v)for v in records))
    good=[k for k in common if all(w[k]['ratio']>1 for w in records)]
    return max(good,key=lambda k:(min(w[k]['ratio']for w in records),k),default=VENDOR)


def execute(m,job,env,data,prof,folder,config,rec,write,phase,check,vendor,tol,tp,params):
    from shape_routes import catalog
    entry='forward'
    inputs=data['inputs']
    expected=data['native_public_output']
    oracle=data['eager_fp32_public_output']
    bank=WholeBank(data,vendor,tol,prof)
    changes,tuning={},{}
    audit=dict(scope='fixed request comparison only',input=m['input_sha256'],uid=fingerprint(entry,inputs),
               checks={},timings=[],rejected={},revision=m['revision'],dtype=m['dtype'])
    def save():
        write('stable-probe.json',audit)
        write('stable-audit.json',bank.stats)
        write('joint-search.json',bank.report)
        write('flagtree-tuning.json',tuning)
    try:
        with controls(changes),session(tuning,counter=prof.pr32_count,factory=JointSession),selection_scope(),guards():
            phase('original public request')
            ref,event=bank.run(entry,inputs,VENDOR,observe=True)
            shape=tuple(event['shape'])
            bank.hot[entry]={shape}
            audit['shape']=shape
            y,e=bank.run(entry,inputs,'joint/probe')
            if not valid(y,ref) or e['calls']!=1:
                raise ValueError('Incomplete public tensor graph')
            program=bank.last[entry]
            space=program.space
            p=space.families.get('parallel',0)
            plans=[VENDOR]
            if p and space.legal(p):
                plans.append(recipe(program.signature,p))
                if space.borrow and space.legal(p|space.borrow):
                    plans.append(recipe(program.signature,p|space.borrow))
            plans.extend(n for n in catalog(m['dtype']) if n.startswith('fixed/'))
            audit['plans']=plans
            def run(route):
                y,e=bank.run(entry,inputs,None if route==VENDOR else route)
                if route!=VENDOR and (e['route']!=route or not e['calls'] or tuple(e['shape'])!=shape):
                    raise ValueError('Expected the exact compiled candidate on the original input')
                if route.startswith('joint/') and route!=e['applied']:
                    raise ValueError('Mismatched execution')
                if e['submits'][3]:
                    raise RuntimeError('P800 launch failure')
                return y,e
            allowed=[]
            for name in plans:
                phase('validate '+name)
                try:
                    before=time.perf_counter()
                    y,first=run(name)
                    t=time.perf_counter()-before
                    diag=check_public(y,oracle,expected,tol)
                    audit['checks'][name]=dict(first_s=t,first=first,comparison=diag)
                    if not valid(y,ref) or not diag['contract_passed'] or not diag['numerical_passed']:
                        raise ValueError('Incomplete output contract or out-of-tolerance public tensor')
                    for _ in range(3):
                        y,e=run(name)
                        if e['builds'] or e['tuning']:
                            raise ValueError('Unstable plan')
                    allowed.append(name)
                except Exception as exc:
                    reject_or_raise(exc)
                    if name==VENDOR:
                        raise
                    audit['rejected'][name]=str(exc)[-900:]
                finally:
                    save()
                check()
            if len(allowed)<2:
                raise ValueError('No verified compiled forward for original request')
            for index in range(2):
                phase('fixed comparison window '+str(index+1))
                rows={name:[]for name in allowed}
                for order in windows(allowed if not index else allowed[::-1]):
                    for name in order:
                        y,e=run(name)
                        if e['builds'] or e['tuning']:
                            raise ValueError('Rebuild during fixed timing')
                        rows[name].append(e)
                audit['timings'].append(dict(samples=rows,summary=summarize(rows)))
                check()
                save()
            if tp!=params(vendor) or tp!=params(data['adapter']):
                raise ValueError('Parameter precision changed')
            audit.update(winner=stable_candidate([z['summary']for z in audit['timings']]),complete=True)
            rec.update(status='Success',policy='stable-probe',scope=audit['scope'],winner=audit['winner'])
    finally:
        save()


def test_comparison():
    for n in range(2,8):
        names=[VENDOR]+list(map(str,range(1,n)))
        steps=list(windows(names))
        assert len(steps)==32 and all(steps[i]==steps[i+1][::-1]for i in range(0,32,2))
        assert all(sorted(v)==sorted(names)for v in steps)
    assert stable_candidate([{VENDOR:{'ratio':1},'f':{'ratio':2}},
                             {VENDOR:{'ratio':1},'f':{'ratio':.99}}])==VENDOR
    assert stable_candidate([{VENDOR:{'ratio':1},'f':{'ratio':1.4}},
                             {VENDOR:{'ratio':1},'f':{'ratio':1.2}}])=='f'
    return True
