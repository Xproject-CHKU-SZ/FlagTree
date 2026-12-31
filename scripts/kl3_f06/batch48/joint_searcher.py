"""Bounded search over complete tensor programs. Scores are whole calls, never sums of op estimates."""
from collections import Counter
import math
import statistics
from joint_graph import Program, selection
from shape_routes import Bank
from model_policy import reject_or_raise


def recipe(sig,mask):
    return 'joint/'+sig+'/'+format(mask,'x')


def decode(name):
    if name=='joint/probe':
        return 'probe'
    prefix,sig,mask=name.split('/')
    n=int(mask,16)
    if prefix!='joint' or n<=0 or recipe(sig,n)!=name:
        raise ValueError('Malformed fusion cover')
    return sig,n


def check_layout(bank,entry,values,name,y):
    """For any borrowed projection compare the same plan with dense slices, outside timing."""
    import torch
    from length_runner import tensors,valid
    sig,mask=decode(name)
    program=bank.last[entry]
    borrow=getattr(program.space,'borrow',0)
    if not mask & borrow:
        return
    original=recipe(sig,mask & ~borrow)
    truth,event=bank.run(entry,values,original)
    if event['applied']!=original or program is not bank.last[entry] or not valid(y,truth):
        raise ValueError('Invalid dense projection control')
    for a,b in zip(tensors(y),tensors(truth)):
        tol=.003 if a.dtype==torch.float16 else .0003
        if a.is_floating_point() and not torch.allclose(a,b,rtol=tol,atol=tol):
            raise ValueError('The strided projection changed public output values')
    found=bank.report.setdefault('layouts',{}).setdefault(name,dict(reference=original,calls=0))
    found['calls']+=1


class WholeBank(Bank):
    from joint_cuts import CutProgram as program_type
    def __init__(self,*args):
        super().__init__(*args)
        self.programs={}
        self.report=dict(captures={},checks={},search={},shapes={})
        self.last={}

    def prepare(self,entry,route):
        if not route.startswith('joint/'):
            return super().prepare(entry,route)
        if entry not in self.programs:
            self.programs[entry]=[]
            self.report['captures'][entry]=[]
        def compile_graph(gm,examples):
            fn=self.program_type(gm,examples,self.report['captures'][entry])
            self.programs[entry].append(fn)
            return fn
        fns,proof,metrics=super().prepare(entry,'joint',compiler=compile_graph,fullgraph=True)
        selected=decode(route)
        def wrap(fn):
            def run(*args,**kwargs):
                token=selection.set(selected)
                try:
                    result=fn(*args,**kwargs)
                    frame=proof.batch
                    if sum(frame['graphs'].values())!=1:
                        raise ValueError('Expected a single complete device graph')
                    self.last[entry]=self.programs[entry][next(iter(frame['graphs']))]
                    return result
                finally:
                    selection.reset(token)
            return run
        return {k:wrap(fn) for k,fn in fns.items()},proof,metrics

    def run(self,*args,**kwargs):
        out,event=super().run(*args,**kwargs)
        if event['route'].startswith('joint/') and not kwargs.get('public'):
            p=self.last[event['entry']]
            event.update(cover=p.signature,graph_count=event['calls'],applied=p.applied)
            if event['route']!='joint/probe' and event['route']!=p.applied:
                raise ValueError('Requested plan and actual forward graph differ')
            if event['calls']!=1:
                raise ValueError('Multiple graphs at the published tensor entry')
            counters=self.report['shapes'].setdefault(event['route'],{})
            name=event['entry']+'/'+'x'.join(map(str,event['shape']))
            item=counters.setdefault(name,dict(calls=0,builds=0))
            item['calls']+=1
            item['builds']+=event['builds']
        return out,event


def explore(space,measure,*,width=3,budget=22):
    # The anchors explicitly include the joint plan. A locally slower region
    # can be required by a faster whole graph and must not be pruned a priori.
    seen=set()
    timings={}
    layers=[]
    def visit(plans):
        ran=[]
        for mask in plans:
            if len(seen)>=budget:
                break
            if mask in seen or not mask or not space.legal(mask):
                continue
            seen.add(mask)
            cost=measure(mask)
            if cost is not None and math.isfinite(cost) and cost>0:
                timings[mask]=cost
            ran.append(hex(mask))
        if ran:
            layers.append(ran)
        return bool(ran)
    from reunion_routes import anchors
    # Reserve the original exploration budget in addition to protected cuts.
    seeds = list(dict.fromkeys([*space.seeds(), *anchors(space)]))
    budget += len(seeds) - len(space.seeds())
    visit(seeds)
    while len(seen)<budget and timings:
        best=sorted(timings,key=timings.get)[:width]
        # Cross the masks as well as changing individual edges. Every feasible
        # result must be timed as a full graph, including any layout copies.
        trials=[a&b for a in best for b in best if a!=b]
        trials.extend(space.extend(a,b) for a in best for b in best if a!=b)
        nb=[list(space.neighbours(m))for m in best]
        trials.extend(m for group in zip(*nb)for m in group)
        if not visit(trials):
            break
    return sorted(timings,key=timings.get),layers


def inventory(task):
    from length_runner import valid
    bank=task.bank
    groups={}
    # Group names are facts about observed tensors. They do not enter the
    # graph cover identity, which is shared across the whole input stream.
    for k,samples in task.samples.items():
        for entry,values in samples:
            ref,_=bank.run(entry,values)
            y,e=bank.run(entry,values,'joint/probe')
            if e['group']!=k or not valid(y,ref):
                raise ValueError('Graph capture changed the output contract')
            program=bank.last[entry]
            if k in groups and groups[k].signature!=program.signature:
                raise ValueError('A bucket spans incompatible tensor programs')
            groups[k]=program
    return groups


def search(task,groups,previous=None):
    from length_runner import valid
    from row_kernel import verify
    import torch
    bank=task.bank
    counts=Counter(t['group']for t in task.trace)
    winners,ranked,common,required={},{},{},{}
    report=bank.report['search']
    by_entry={}
    for group,program in groups.items():
        entry=task.samples[group][0][0]
        by_entry.setdefault((entry,program.signature),[]).append(group)
    for (entry,sig),keys in by_entry.items():
        space=groups[keys[0]].space
        ledger=report[entry+'|'+sig]=dict(trials={},groups=keys,counts={k:counts[k] for k in keys})
        costs={}
        for key in keys:
            ranked[key]={}
        def measure(mask):
            name=recipe(sig,mask)
            task.phase('joint '+entry+' '+hex(mask))
            result=ledger['trials'][name]=dict(timings={},attempt=hex(mask))
            try:
                for key in keys:
                    samples=task.samples[key]
                    times=[]
                    for sample in samples:
                        e,values=sample
                        base,_=bank.run(e,values)
                        y,event=bank.run(e,values,name)
                        if not valid(y,base) or event['group']!=key:
                            raise ValueError('Candidate broke output contract')
                        check_layout(bank,e,values,name,y)
                        # Check actual residual writes once for each distinct ABI.
                        program=bank.last[e]
                        for site in program.record['policies'][hex(mask)]['rows']:
                            k=str(sorted(site.items()))
                            if k not in bank.report['checks']:
                                typ={'torch.float16':torch.float16,'torch.float32':torch.float32}[site['dtype']]
                                bank.report['checks'][k]=verify(site['width'],typ,site['eps'],site['dual'])
                        obs=[]
                        for i in range(3):
                            _,ev=bank.run(e,values,name)
                            if ev['calls']!=1 or ev['tuning'] or ev['builds']:
                                raise ValueError('Unstable measured graph')
                            obs.append([ev['ns'],ev['inside']])
                        times.append(obs)
                    result['timings'][key]=times
                # Vendor kernels remain eligible even if no Triton is launched.
                scores={k:statistics.mean(statistics.median(row[0]for row in vs)for vs in t)
                        for k,t in result['timings'].items()}
                cost=sum(scores[k]*counts[k]for k in keys)
                result['weighted_ns']=cost
                result['all_emit']=all(row[1]>0 for t in result['timings'].values()for vs in t for row in vs)
                costs[name]=cost
                for k in keys:
                    ranked[k][name]=scores[k]
                return cost
            except Exception as exc:
                reject_or_raise(exc)
                result['rejection']=str(exc)[:420]
            finally:
                task.write('joint-search.json',bank.report)
        if previous:
            names=sorted(set(previous['common'][k]for k in keys)|set(previous['specialized'][k]for k in keys)
                         |{previous['choices'][k]for k in keys if previous['choices'][k]!='eager'}
                         |{previous['required'][k] for k in keys if k in previous['required']})
            for name in names:
                signature,mask=decode(name)
                if signature!=sig or not space.legal(mask) or measure(mask) is None:
                    raise ValueError('Saved graph failed revalidation')
            ledger['revalidated']=names
            shared=previous['common'][keys[0]]
        else:
            order,layers=explore(getattr(space,'original',space),measure)
            ledger['layers']=layers
            if not order:
                raise ValueError('No joint cover passed for '+entry)
            if hasattr(space,'refine'):
                ledger['original_trials']=list(ledger['trials'])
                ledger['original_winner']=recipe(sig,order[0])
                order=space.refine(order,layers,ledger['trials'],measure)
            shared=recipe(sig,order[0])
        ledger['shared']=shared
        emitting={name:t for name,t in costs.items()if ledger['trials'][name]['all_emit']}
        control=previous['required'].get(keys[0]) if previous else (min(emitting,key=emitting.get) if emitting else None)
        if control and control in emitting:
            required.update(dict.fromkeys(keys,control))
        ledger['require_emission_control']=control
        for k in keys:
            common[k]=shared
            winners[k]=previous['specialized'][k] if previous else min(ranked[k],key=ranked[k].get)
        task.write('joint-search.json',bank.report)
    task.write('ranking.json',dict(ranking=ranked,best=winners,shared=common,rejected={
        key+'|'+name:t['rejection']for key,ledger in report.items()
        for name,t in ledger['trials'].items()if 'rejection'in t}))
    return common,winners,required if required.keys()==common.keys() else {}
