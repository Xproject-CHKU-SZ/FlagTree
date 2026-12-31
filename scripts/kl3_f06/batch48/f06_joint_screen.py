"""Select full task trials from matched candidate evidence. Never splice scores."""
from collections import Counter
from statistics import median
from f06_total_plan import geometry,propose

def crossing(task, samples, picks, vendor, retained, check, fingerprint, timing):
    entries,counts=geometry(task.trace)
    offers,original=propose(task.trace,samples,vendor)
    uniform=[k for k in original['plans'] if k.startswith('uniform-')]
    if not uniform:return offers,original
    reference=min(uniform,key=original['estimated_delta_ns'].get)
    intact=original['plans'][reference]
    changes=[k for k,old in intact.items()
             if any(p[k]!=old for p in offers.values() if p not in [original['plans'][a] for a in uniform])]
    def impact(k):
        return counts[k]*max([t[1] for v in samples.get(k,{}).values() for t in v]or[0])
    # All high-weight anchors plus disputed singleton changes within a fixed budget.
    keys=list(dict.fromkeys([*picks,*sorted(changes,key=impact,reverse=True)]))[:16]
    measured={}
    for index,k in enumerate(keys):
        if not samples.get(k):continue
        check()
        entry,shape=entries[k]
        values=retained[entry,shape]
        if fingerprint(entry,values)!=next(t['digest']for t in task.trace if t['group']==k):
            raise ValueError('Different matched input')
        names=sorted(samples[k])
        order=names[:1]+[vendor]+names[1:]
        rounds=[]
        # Keep two matched pairs. Each implementation starts one pair
        # and finishes one pair. Alternate the first route across groups.
        rev=order[::-1]
        cycle=[order,rev,rev,order] if index%2==0 else [rev,order,order,rev]
        for seq in cycle:
            times={}
            for name in seq:
                _,event=task.bank.run(entry,values,None if name==vendor else name)
                if name!=vendor and event['group']!=k:
                    raise ValueError('Mismatched candidate group')
                times[name]=timing(event,name)
            rounds.append(times)
        measured[k]=rounds
        # Exact same vendor observation for both candidates in each order.
        for name in names:
            samples[k][name]=[[row[vendor],row[name]] for row in rounds]
    offers,screen=propose(task.trace,samples,vendor)
    reference=min(uniform,key=screen['estimated_delta_ns'].get)
    intact=screen['plans'][reference]
    intact_plans={k:screen['plans'][k] for k in uniform if k in offers}
    if not intact_plans:raise ValueError('Lost intact controls')
    audit={}
    mix=dict(intact)
    for key,rounds in measured.items():
        a=intact[key]
        b=screen['plans']['weighted'][key]
        if a==b:continue
        def paired(t,v):
            return (rounds[t][v]+rounds[t+1][v])/2
        deltas=[paired(i,a)-paired(i,b) for i in (0,2)]
        same=max(abs(paired(0,v)-paired(2,v)) for v in (a,b))
        accepted=min(deltas)>0 and sum(deltas)>same
        audit[key]=dict(benefit_ns=deltas,repeat_span_ns=same,accept=accepted,count=counts[key])
        if accepted:mix[key]=b
    if mix not in intact_plans.values() and mix!=screen['plans']['eager']:
        intact_plans['crossed']=mix
        screen['plans']['crossed']=mix
    screen.update(ungated=original,matched=measured,changed=audit,anchor=reference,
                  finalists=list(intact_plans),unchecked_changes=sorted(set(changes)-set(measured)))
    return intact_plans,screen

def assess_mix(policy,records,blocks):
    """Screen redundant proposals on changed calls only. Preserve unmeasured paths."""
    if not records or not policy:return True,{}
    from bucket_policy import VENDOR
    valid=[r for r in records if sum(r['candidate_ns'])<sum(r['vendor_ns'])
           or all(x==VENDOR for x in r['routes'].values())]
    if not valid:return True,dict(observed=False)
    base=min(valid,key=lambda x:sum(x['candidate_ns']))
    changed=[k for k,v in policy.items() if base['routes'][k]!=v]
    details=dict(anchor=base['label'],changed=changed,benefit_ns=[0,0],observed=True)
    if not changed:return False,details
    for key in changed:
        other=next((r for r in records if r['routes'][key]==policy[key]),None)
        if other is None:
            details['observed']=False
            return True,details
        for j in (0,1):
            def ns(label):
                return sum(x['ns'] for x in blocks[label][j]['rows'] if x['group']==key)
            details['benefit_ns'][j]+=ns(base['label'])-ns(other['label'])
    return max(details['benefit_ns'])>0,details

