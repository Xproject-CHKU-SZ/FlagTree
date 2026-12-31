"""Backend evidence for Inductor's region cover. No torch or model dependency."""
from collections import Counter
import re

LIMITS = {'l1d':786432,'l1w':1310720,'uni_sram':1605632}
def storage(text):
    # The pass assigns bufferNum per allocation, even for a one-stage source.
    # Count conditional/dynamic allocations too. This is a conservative upper
    # bound, not a measured peak or permission to exceed a hardware limit.
    arenas={a:dict(limit_B=n,allocs=[],single_B=0,upper_B=0,multi_B=0) for a,n in LIMITS.items()}
    for l in text.splitlines():
        if 'memref.alloc(' not in l:continue
        name=re.search(r'\bsram = "(\w+)"',l)
        size=re.search(r'\bbufferSize = (\d+) : index',l)
        copies=re.search(r'\bbufferNum = (\d+) : index',l)
        if not all((name,copies,size)) or name[1] not in arenas:
            raise ValueError('unclassified allocation')
        s,b=int(size[1]),int(copies[1])
        if min(s,b)<=0:raise ValueError('unbounded allocation')
        part=arenas[name[1]]
        part['allocs'].append([s,b,'to_eliminate' in l])
        part['single_B']+=s
        part['upper_B']+=s*b
        part['multi_B']+=s*(b>1)
    for name,x in arenas.items():
        x['headroom_B']=x['limit_B']-x['upper_B']
        if not x['single_B']:raise ValueError('missing partition '+name)
    return arenas

def stage_map(text):
    # Each key is a real SDNN engine id. Keep transfers and dependencies
    # separate from estimated bytes (which depend on the dynamic M and K).
    ports=[]
    for l in text.splitlines():
        op=re.match(r'\s*sdnn\.(dma in|dma out|dma cvt|ds|mma)\b',l)
        if op is None:continue
        core=re.search(r'\bcore_id = (\d+) : i32\b',l)
        if not core:raise ValueError('unassigned engine')
        mem=re.findall(r'memref<([^,>]+)',l)
        ports.append([op[1],int(core[1]),mem[0] if mem else '',mem[-1] if mem else ''])
    return ports

def describe(text,ir,opt):
    if not opt.cluster_num or opt.core_num!=64 or opt.arch!=3:
        raise ValueError('unverified compute geometry')
    p=dict(clusters=opt.cluster_num,core_budget=opt.core_num,groups=ir['groups'],
           cores_per_group=ir['cores'],compile_grid=list(opt.grid))
    if ir['sdnn']:
        parts=storage(text)
        ports=stage_map(text)
        src=[c for op,c,*_ in ports if op=='dma in']
        if not src or src!=([1,6]*len(src))[:len(src)] or not any(a[0]=='mma' for a in ports):
            raise ValueError('unproven SDNN core schedule')
        geometry=sorted(set(tuple(map(int,m)) for m in re.findall(
            r'matmul_shape = array<i64: (\d+), (\d+), (\d+)>.*?tile_size = array<i64: (\d+), (\d+)>',text)))
        if len(geometry)>1:raise ValueError('multiple MMA domains')
        p.update(mma=geometry,parts=parts,ports=ports,dma_in=src,
                 engines=sorted({op[1]for op in ports}),wait_sites=text.count('wait = array<'))
    elif ir['cores'] and ir['groups'] and ir['groups']*ir['cores']>opt.core_num:
        raise ValueError('group capacity')
    return p

def waves(blocks,clusters):
    return (blocks+clusters-1)//clusters

def dot_model(ir,p,v,m,n,k,rates):
    """Padded grid traffic, DMA port imbalance and exposed pipeline slots.
    Direct GEMM and fused GEMM share panel reloads. The common floor is
    subtracted once per geometry by reference(), not recharged on every edge.
    """
    stage,(bm,bn,bk,_)=v
    physical=ir['physical']
    parts=physical['parts']
    for s,t in parts.items():
        if t['headroom_B']<0:raise ValueError('partition upper bound '+s)
    clusters=physical['clusters']
    nb=waves(m,bm)*(n//bn)
    loops=k//bk
    if list(physical['compile_grid'])!=[waves(m,bm),n//bn,1] or n%bn or k%bk:
        raise ValueError('inconsistent tiles')
    # Qualified F06 templates use fp16 source operands and output. Distinguish
    # the mask on the row dimension from the weight panel and the bias.
    # Sum per static site, and replay only the K-loop input ports.
    mm,mk,mn,tm,tn=physical['mma'][0] if physical['mma'] else (bm,bk,bn,0,0)
    if (mm,mk,mn)!=(bm,bk,bn) or tm>bm or tn>bn:
        raise ValueError('MMA geometry mismatch')
    panel='?' if tn and bn%tn else str(tn or bn)
    volume=Counter()
    reads=Counter()
    dst=Counter()
    sites=Counter()
    for op,c,src,dest in physical['ports']:
        if op=='dma out':
            if dest!=f'?x{panel}xf16':raise ValueError('unclassified write')
            dst[c]+=2*bm*bn
        if op!='dma in':continue
        if src==f'{bn}xf16':role='bias';amt=2*bn
        elif src==f'{bk}x{panel}xf16':role='rhs';amt=2*bk*bn
        elif src==f'?x{bk}xf16' and dest.endswith('xf16'):role='lhs';amt=2*bm*bk
        elif src==f'?x{bn}xf16':role='side';amt=2*bm*bn
        else:raise ValueError('unclassified read')
        sites[role]+=1
        if role in ('lhs','rhs') and not p.unroll:amt*=loops
        volume[role]+=amt
        reads[c]+=amt
    if (volume['lhs']!=2*bm*k or volume['rhs']!=2*k*bn or volume['bias']!=2*bn
        or volume['side']!=2*bm*bn*(p.count-1) or sum(dst.values())!=2*bm*bn):
        raise ValueError('DMA proof incomplete')
    # Max service work on the busier of two inbound engines, respecting
    # distinct output engines. These are proxies; flagged in the audit.
    demand=sum(reads.values())+sum(dst.values())
    critical=max(demand,2*max(reads.values()))
    rounds=waves(nb,clusters)
    launched=rounds*clusters
    # The internal MMA may further divide the block. A partially full
    # last panel still occupies an issue slot. Do not charge the traffic
    # of the entire tile once per internal panel.
    sub_m=tm or bm
    sub_n=tn or bn
    internal=waves(bm,sub_m)*waves(bn,sub_n)
    fill=(bm*bn)/(sub_m*sub_n*internal)
    memory=critical*launched/rates.bytes_per_us
    compute=2*bm*bn*k*launched/(fill*rates.ops_per_us)
    # Only a fraction of the load chain may actually be multi-buffered.
    # Slots in an arena cannot pay for missing slots in another one.
    coverage=min(t['multi_B']/t['single_B']for t in parts.values())
    depth=min(loops,stage,min(max(r[1]for r in t['allocs'])for t in parts.values()))
    overlap=coverage*(loops-1)/loops if depth>=2 else 0.
    # Waves lacking useful work or a distinct buffer get no overlap credit.
    elapsed=max(compute,memory)+(1-overlap)*min(compute,memory)
    return dict(grid_blocks=nb,cluster_rounds=rounds,active_fraction=nb/launched,
                mma_panels=internal,mma_fill=fill,tile_role_B=dict(volume),input_per_core_B=dict(reads),output_per_core_B=dict(dst),
                grid_traffic_B=demand*nb,critical_tile_B=critical,compute_us=compute,memory_us=memory,
                coverage=coverage,effective_depth=depth,overlap_estimate=overlap,
                max_partition=max(t['upper_B']/t['limit_B'] for t in parts.values()),
                pipeline_us=elapsed)

def estimate(ir,p,v,m,n,k,rates,cost):
    if 'physical' not in ir:raise ValueError('missing backend evidence')
    if p.root=='dot':
        if not ir['sdnn']:raise ValueError('missing SDNN lowering')
        return dot_model(ir,p,v,m,n,k,rates)
    st,(rows,groups,whole)=v
    d=ir['physical']
    blocks=waves(m,rows)
    rounds=waves(blocks,d['clusters'])
    utilization=blocks/(rounds*d['clusters'])
    if p.root=='row' and (d['groups']!=groups or d['cores_per_group']*groups!=d['core_budget']):
        raise ValueError('unproven row concurrency')
    # No synthetic SDNN partitions for vector code. Use observed groups,
    # transfer offsets and llc spills/reloads instead.
    return dict(grid_blocks=blocks,cluster_rounds=rounds,active_fraction=utilization,
                concurrent_groups=d['clusters']*groups,depth=st,issued_rounds=rounds*st,
                idle_us=max(0.,cost-rates.launch_us)*(1/utilization-1))

def reference(rows):
    # Compare admissible schedules of one boundary. Absolute floor for
    # extra input/output, tail, and reductions is charged by the IR graph.
    return min((r['estimate']['pipeline_us'] for r in rows if 'pipeline_us' in r.get('estimate',{})),default=0.)

def price(p,v,m,n,k,rates,cost,ir,est,floor,legacy):
    if p.root!='dot':
        val,reason=legacy(p,v,m,n,k,rates,cost,ir)
        return (None,reason) if reason else (val+est['idle_us'],None)
    tail=2*((-m)%v[1][0])*n*max(k/rates.ops_per_us,1/rates.bytes_per_us)
    # The physical frontier can exceed the dense lower bound due to reloads.
    # Only charge the exposed tail plus the excess over the best feasible
    # same-boundary mapping. Include storage pressure as a bounded tie cost.
    gap=est['pipeline_us']-floor
    est.update(excess_us=gap,floor_us=floor)
    return tail+gap+rates.launch_us*est['max_partition'],None

