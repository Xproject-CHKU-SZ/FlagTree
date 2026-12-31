"""Reopen a legal dot schedule only when the first geometry cannot serve a new one.
Partial results and unverified schedules never become a launch plan.
"""
from types import SimpleNamespace
from f06_joint_cost import CACHE, MAX_LOWERINGS, dots, authorized, feedback, key_of, request
from f06_ir_plan import Rates

def refresh(p,plan,xs,dims,eps,log):
    original=authorized(p,plan,xs,dims)
    if original or p.root!='dot' or tuple(plan[0][1:])!=tuple(dims[1:]):return original
    # For symbolic height, a new factory row class can have a disjoint legal
    # menu. Do not force the initial block on the tail, or change graph outputs.
    m,n,k=dims
    if min(n,k)<16 or m<1 or k%16 or n%16 or (m+1024)*max(k,n)>=2**31-1024 or n*k>=2**31-1024:
        return []
    live=set(dots(p,m,n,k,(xs[0],xs[1].t())))
    wanted={key_of(request(p,m,n,k,eps,t))for t in live}
    if not live or len(CACHE.keys()|wanted)>MAX_LOWERINGS:
        log['reopened']=dict(count=len(live),status='no legal schedule or feedback budget')
        return []
    if set(dots(p,m,n,k))!=live:
        log['reopened']=dict(count=len(live),status='inconsistent geometry')
        return []
    rates=Rates()
    score=rates.time(2*m*n*k,2*(m*k+n*k+m*n*p.count+n))
    choices,proof=feedback([((0,),SimpleNamespace(program=p),tuple(dims),eps,score,0.)],rates)
    variants=[r['variant']for r in choices.get((0,),[]) if r['variant'] in live]
    # A small tail can be launch dominated. Keep the second stage of
    # either admitted tile if the gap is less than one launch. No revival
    # of a backend or memory rejection. Cap at two tiles by two stages.
    tiles={tile for st,tile in variants}
    if variants:
        cutoff=choices[(0,)][0]['predicted_us']+rates.launch_us
        for row in proof['regions'][0]['candidates']:
            v=row['variant']
            if (row.get('reject')=='bounded calibration' and v[1] in tiles and v in live
                    and v not in variants and row['predicted_us']<=cutoff and len(variants)<4):
                variants.append(v)
                row['initial_reject']=row.pop('reject')
                row['extra_trial']='same tile at alternate stage within launch cost'
    log['reopened']=dict(count=len(live),status='checked',lower_ns=proof['lower_ns'],
        candidates=proof['regions'][0]['candidates'],physical={k:z.get('ir',{}).get('physical') for k,z in proof['profiles'].items()},ir={k:z.get('ir',{}).get('sha')for k,z in proof['profiles'].items()})
    return variants

