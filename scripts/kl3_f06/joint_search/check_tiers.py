"""Non-device regression and receipt replay for graph admission and final selection."""
import argparse
import ast
import collections
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import os
import math
import statistics
from types import SimpleNamespace as NS
from unittest.mock import patch
from scripts.log_archive import LogPath as Path
import tier_cost
import tier_release
import tier_search
from tier_weights import PROVENANCE, WEIGHTS


def classes(files):
    # Use the exact control and legality code without loading a GPU backend.
    env = dict(defaultdict=collections.defaultdict,Counter=collections.Counter,
               combinations=__import__('itertools').combinations,dataclass=dataclass,
               math=math,statistics=statistics)
    for name, names in [('joint_graph', ['Region','Space']), ('joint_cuts',['Cuts']),
                        ('reunion_routes',['anchors']), ('joint_searcher',['recipe','decode','explore','search']),
                        ('reunion',['covers'])]:
        tree = ast.parse(files[name+'.py'])
        nodes = [v for v in tree.body if getattr(v,'name',None) in names]
        assert len(nodes)==len(names)
        exec(compile(ast.Module(body=nodes,type_ignores=[]),name,'exec'),env)
    return NS(**env)


def space(q, rec):
    base, views, fields = [], 0, {}
    for family,nodes,attrs in rec['regions']:
        if family in ('parallel','row','gelu','delegate'):
            base.append(q.Region(family, tuple(nodes),tuple(attrs)))
        elif family=='borrow':
            views=attrs[0]
        else:
            fields[family]=attrs
    removed = {k:[sum(1<<i for i,r in enumerate(base) if idx in r.nodes
                        and r.family in ('gelu','parallel')) for idx in fields.get(k, [])]
                        for k in ('square','expand','contract')}
    result=q.Cuts(q.Space(base),fields,views,removed)
    assert len(result.regions)==len(rec['regions'])
    assert all((a.family,list(a.nodes),list(a.detail))==tuple(b) for a,b in zip(result.regions,rec['regions']))
    return result


def test(q):
    desc = dict(regions=[['parallel',list(range(i,i+3)),[96]] for i in range(0,18,3)]
                + [['delegate',[],[]],['packed',[],list(range(6))],['borrow',[],[63]]],
                copy_eligible='0x3f')
    g = tier_search.scoring(desc,'float16',[(2,10)])
    assert not tier_search.scoring(desc,'unknown',[(2,3)]) and not tier_search.scoring(desc,'float16',[])
    assert not tier_search.scoring(desc,'float32',[(2,-1)])
    assert not tier_search.scoring(dict(regions=[['bad', [], []]]),'float32',[(2,1)])
    assert not tier_search.scoring(dict(regions=desc['regions'][:2]),'float16',[(2,3)])
    assert not tier_search.identity() and tier_search.admit(None,None,None,None,None) is None
    raw={'anchor-0':{}}
    assert tier_search.finalists(raw,{})[0] is raw
    assert g.features(1)[1]['split_copy_proxy']==960
    assert g.features(257)[1]['split_copy_proxy']==0
    assert g.features(1)[1]['launches_saved']==-1 and g.features(257)[1]['launches_saved']==2
    assert g.features(1)[1]['split_copy_proxy']*2==tier_search.scoring(desc,'float16',[(2,20)]).features(1)[1]['split_copy_proxy']
    sp = space(q, desc)
    assert not sp.legal(256) and not sp.legal(255) and sp.legal(257)
    with patch.dict(os.environ,F06_THREE_STAGE='1'):
        assert tier_search.identity()['fit']==PROVENANCE
        def run(f):
            v={'trials':{}}
            def measure(n):
                k = hex(n)
                assert k not in v['trials'] and sp.legal(n)
                v['trials'][k]=dict(attempt=k)
                return f(n)
            return tier_search.pick(sp,g,measure,v),v
        (w,_),d=run(lambda n:0.01 if n==63 else 2)
        assert w[0]==63 and set((63,319)).issubset(w)
        assert run(lambda n:None)[0][0]==[]
        assert run(lambda n:math.inf)[0][0]==[]
        assert run(lambda n:-1)[0][0]==[]
        groups={'k':NS(space=sp,record=desc,signature='s')}
        def synthetic(enabled):
            bank=NS(report={'search':{},'checks':{}},last={})
            calls=[]
            task=NS(m={'dtype':'float16'},samples={'k':[('test',1)]},bank=bank,
                    trace=[dict(group='k',shape=(2,10))],phase=lambda *a:None,write=lambda *a:None)
            def execute(e,v,name=None):
                if name is None:
                    return 1,{}
                sig,mask=q.decode(name)
                calls.append(mask)
                program=groups['k']
                program.record.setdefault('policies',{})[hex(mask)]=dict(rows=[])
                bank.last[e]=program
                return 1,dict(group='k',calls=1,builds=0,tuning=0,inside=0,ns=11 if mask==63 else 12)
            def raise_error(e):
                raise e
            bank.run=execute
            q.search.__globals__.update(reject_or_raise=raise_error,check_layout=lambda *a:None)
            deps={'torch':NS(),'row_kernel':NS(verify=None),'length_runner':NS(valid=lambda x,y:x==y),
                  'reunion_routes':NS(anchors=q.anchors)}
            with patch.dict('sys.modules',deps),patch.dict(os.environ,F06_THREE_STAGE=enabled):
                plans=q.covers(task, groups)
                assert plans['common']['k']=='joint/s/3f'
                keep,meta=tier_search.finalists(plans,bank.report['search'])
            return calls, plans, keep, meta
        a,plans,keep,log=synthetic('0')
        assert plans is keep and log['fallback']=='full'
        b,plans,keep,log=synthetic('1')
        assert len(b)<len(a) and keep['common']==plans['common'] and keep['per-length']==plans['per-length']
        assert tier_search.finalists(plans,{'x':{}})[0] is plans
        assert d['tiered']['tested']==len(w)
    return dict(legacy_calls=len(a),tiered_calls=len(b),all_vendor_launches=True)


def replay(q, rec, dtype, trace, ledger):
    sp=space(q,rec)
    mask_trials={int(v['attempt'],16):v for v in ledger['trials'].values() if v.get('weighted_ns')}
    assert all(sp.legal(m) for m in mask_trials)
    rows=[r for r in trace if r['group'] in ledger['counts']]
    assert collections.Counter(r['group'] for r in rows)==ledger['counts']
    graph=tier_search.scoring(rec,dtype,[r['shape'] for r in rows])
    if not graph:
        return dict(fallback=True,old=len(mask_trials),admitted=len(mask_trials))
    seen={}
    audit=dict(trials={})
    def measure(mask):
        assert sp.legal(mask) and mask not in seen
        # Never invent timings for unmeasured configurations.
        row=mask_trials.get(mask)
        audit['trials'][hex(mask)] = row or dict(attempt=hex(mask))
        cost=row.get('weighted_ns') if row else None
        seen[mask]=cost
        return cost
    valid,_=tier_search.pick(sp,graph,measure,audit)
    assert valid
    best=min(mask_trials,key=lambda z:mask_trials[z]['weighted_ns'])
    top=sorted(mask_trials,key=lambda m:graph.score(m,WEIGHTS)[0])
    return dict(fallback=False, old=len(mask_trials), admitted=len(seen),matched=len(valid),
                unmeasured=len(seen)-len(valid), best=hex(best), picked=hex(valid[0]),
                static_rank=top.index(best)+1,hit=best in seen,
                gap=seen[valid[0]]/seen[best]-1 if best in seen else seen[valid[0]]/mask_trials[best]['weighted_ns']-1,
                planned=len(audit['tiered']['proposals']), selected=[hex(m) for m in seen])


def run(payload, table, training, output):
    sources={}
    def read(p):
        b=p.read_bytes()
        sources[str(p)]=hashlib.sha256(b).hexdigest()
        return json.loads(b)
    evidence=read(training)
    assert sources[str(training)]==PROVENANCE and evidence['coefficients']==WEIGHTS
    assert hashlib.sha256(Path(tier_cost.__file__).read_bytes()).hexdigest()==evidence['features_sha']
    old={n.name:n.read_text() for n in payload.glob('*.py')}
    bundle=tier_release.build(old)
    assert all(old[f]==bundle[f] for f in ['bucket_policy.py','path_frontier.py','joint_cuts.py',
                        'paired_paths.py','reunion_routes.py','native.py','run_model.py','reunion_timing.py'])
    assert bundle['ft_tiles.py'].split('def launch(')[1]==old['ft_tiles.py'].split('def launch(')[1]
    assert bundle['ft_tiles.py'].split('def request_proposals(')[0]==old['ft_tiles.py'].split('def proposals(')[0]
    q=classes(bundle)
    unit=test(q)
    rows=[]
    for item in csv.DictReader(table.read_text(encoding='utf-8-sig').splitlines()):
        d=Path(item['source'])
        meta=read(d/'execution.json')
        assert meta['model']==item['model'] and meta['status']=='Success' and meta['xbench']['passed']
        assert meta['lib']==evidence['compiler'] and item['phase']=='verified'
        held=item['model'] in evidence['excluded']
        file=d/'joint-search.json'
        assert (str(file) in evidence['sources']) != held
        data=read(file)
        trace=read(d/'length-profile.json')['batches']
        for uid,ledger in data['search'].items():
            entry,sig=uid.split('|')
            cap=next(rec for rec in data['captures'][entry] if rec['signature']==sig)
            rows.append(dict(run=item['run'],entry=entry,held=held,**replay(q,cap,meta['dtype'],trace,ledger)))
    out=dict(unit=unit,calibration=PROVENANCE,sources=sources,rows=rows)
    for name,held in (('held',True),('train',False)):
        r=[v for v in rows if v['held']==held]
        assert r
        out[name]={k:sum(v.get(k,0)for v in r)for k in ('old','admitted','matched','unmeasured','hit')}
        out[name].update(groups=len(r),fallback=sum(v['fallback']for v in r),worst=max(v.get('gap',0)for v in r))
    output.write_text(json.dumps(out,indent=2)+'\n')
    print(unit,out['train'],out['held'])
    for r in rows:
        if r['held']:
            print(r['run'],r['entry'],r['old'],r['admitted'],r['static_rank'],r['hit'],round(r['gap']*100,3))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('payload','table','training','output'):
        p.add_argument(name,type=Path)
    run(**vars(p.parse_args()))
