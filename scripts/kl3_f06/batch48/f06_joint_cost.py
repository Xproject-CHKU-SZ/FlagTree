"""Shape-polymorphic region / layout / stage search for external F06."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json, os, sys, tempfile, subprocess, time
from pathlib import Path
import ft_physical as phys
from f06_edge_program import decode, dot_bytes, vector_ok

LIB='e3c7e0672e27efe401de901dbbef53632b6655a3e080babb01d042d74afb2a86'
COMPILER='caf7351a926a2156fafff589c49efe488ad5b9139455e59821b0da7d1d595927'
CACHE={}
MAX_LOWERINGS=96

def key_of(req):
    return sha256(json.dumps(req,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def lower(jobs):
    """Compile through TTXIR once per structural specialization, without device access."""
    import triton
    todo={key:job for key,job in jobs.items() if key not in CACHE}
    if not todo:return 0
    begin=time.perf_counter_ns()
    with tempfile.TemporaryDirectory(prefix='f06-feedback-') as folder:
        dest=Path(folder)/'metrics.json'
        env=dict(os.environ,CUDA_VISIBLE_DEVICES='',XPU_VISIBLE_DEVICES='',PYTHONDONTWRITEBYTECODE='1')
        env.pop('LD_PRELOAD',None)
        root=Path(triton.__file__).resolve().parent.parent
        cmd=[sys.executable,'-B',str(Path(__file__).with_name('f06_joint_probe.py')),str(root),str(dest)]
        # A failed compiler process can never contribute an executable or an estimate.
        try:
            result=subprocess.run(cmd,input=json.dumps(dict(lib=LIB,compiler=COMPILER,jobs=todo)),
                                  capture_output=True,text=True,env=env,timeout=55)
            if result.returncode:
                raise RuntimeError('CPU IR inspector failed: '+result.stderr[-380:])
            values=json.loads(dest.read_text())
            if values.keys()!=todo.keys():raise ValueError('incomplete cost table')
            if env.get('F06_JOINT_ARCHIVE')=='1':
                root=Path(os.environ['BENCH_OUT'])
                for f in Path(folder).glob('joint-*.mlir'):
                    (root/f.name).write_bytes(f.read_bytes())
        except (ValueError,OSError,RuntimeError,subprocess.TimeoutExpired) as e:
            values={key:dict(error=str(e)[:480])for key in todo}
        if len(CACHE)+len(values)>512:CACHE.clear()
        CACHE.update(values)
    return time.perf_counter_ns()-begin

def dots(p,m,n,k,operands=None):
    import ft_tiles
    if operands is None:
        class Meta:
            dtype='torch.float16'
            def __init__(self,x,y):self.shape=(x,y)
            def element_size(self):return 2
        operands=Meta(m,k),Meta(k,n)
    menu,_=ft_tiles.proposals(*operands,m,n,k,True,'linear_bias',frontier=True)
    used=set()
    for tile in menu:
        bm,bn,bk=(tile.kwargs['BLOCK_'+a] for a in 'MNK')
        if p.unroll:
            if k//bk>4:continue
            bm,bn=min(160,bm),min(128,bn)
        if min(bm,bn,bk)<16 or max(bm,0)>1024 or n%bn or k%bk:continue
        for st in (1,2):
            room=dot_bytes(p,bm,bn,bk,st)
            if p.unroll:room+=2*(bm+bn)*(k-bk)+8*bm*bn
            v=st,(bm,bn,bk,tile.num_warps)
            if room<=1605632 and v not in used:
                used.add(v)
                yield v

def vectors(p,m,n):
    if not vector_ok(p,n,m):return
    # Each group owns one active row. Never enlarge the per-core buffer.
    # Map kernels retain the default tested pointwise core layout.
    for st in (1,2):
        for rows in (8,4,2):
            if rows%st or rows//st<2:continue
            groups=rows//st if p.root=='row' else 1
            cols=(n+64//groups-1)//(64//groups)
            full=int(m%rows==0 and p.root=='row')
            if groups>1 and (cols>128 or n%(64//groups)):continue
            if not full and rows!=8:continue
            if p.root=='map' and rows!=8:continue
            yield st,(rows,groups,full)

def request(p,m,n,k,eps,v):
    # The LoopGrid ABI makes M dynamic. The source, presence of a mask,
    # stage count, all compile-time constants and layout remain in the key.
    return dict(program=p.encode(),rows=m if p.root=='dot' else 0,width=n,k=k,eps=eps,variant=v)

def pricing(p,v,m,n,k,rates,base_cost,ir):
    """Bring XPU IR into the common microsecond cost domain. No assumed DMA overlap."""
    stage,opts=v
    launch=rates.launch_us
    if p.root=='dot':
        if not ir['sdnn']:return None,'unexpected backend'
        bm,bn,bk,nw=opts
        slack=(-m)%bm
        # Padded work and additional register/temporary lifetime have a cost.
        tail=max(2*slack*n*k/rates.ops_per_us,2*slack*(k+n)/rates.bytes_per_us)
        pressure=dot_bytes(p,bm,bn,bk,stage)/1605632
        return tail+launch*(pressure+ir['op_count']/max(1,bm*bn)),None
    rows,groups,whole=opts
    if ir['sdnn'] or not ir['dma']:return None,'missing vector memory proof'
    if p.root=='row':
        if (ir['groups']!=groups or ir['cores']*groups!=64 or ir['reductions']!=2
            or not any(g==groups and c*g==64 and w*c>=(n if whole else 1<<(n-1).bit_length())
                       for w,c,g in ir['layouts'])):
            return None,'unproven reduction layout'
    # Unknown offsets on a long vector may be scalarized. Require a competing
    # proven transfer before rejecting a schedule purely on this signal.
    size=4 if p.dtype=='float32' else 2
    tail=((-m)%rows)*n*size/rates.bytes_per_us
    pressure=max(0,ir['loads']-p.count-2*(p.root=='row'))
    extra=launch*(ir['fences']+pressure+max(0,ir['loops']-1))/8
    transfers=max(1,ir['dma'])
    cols=max(1,n//max(1,ir['cores'] or 1))
    extra+=base_cost*ir['unknown']*max(1,cols//16)/transfers
    # Normalize work by issued waves. Cross-core reduce needs exchange, not
    # only a local add. The constants below are an estimate, not measured time.
    programs=(m+rows-1)//rows
    waves=programs*stage
    normal=max(1,(m+7)//8)
    coordination=ir['reductions']*((ir['cores'] or 1)-1).bit_length()
    extra+=base_cost*(coordination/128+pressure/128+ir['arithmetic']/512)*waves/normal
    extra+=launch*max(0,waves/normal-1)
    # Price one potential reload/store per issuing core per wave. Folded
    # comments count static sites, not dynamic accesses or physical registers.
    local_bytes=4*64*waves*(ir.get('spill',0)+ir.get('reload',0))
    extra+=local_bytes/(4*rates.bytes_per_us)
    return tail+extra,None

def feedback(entries,rates):
    jobs={}; searches=[]
    # Breadth before depth. An early boundary must not consume every lowering
    # merely because the backend reports more variants for it.
    entries=sorted(entries,key=lambda e:(-e[1].saved if hasattr(e[1],'saved') else 0,e[0]))
    for ids,code,dims,eps,cost,extra in entries:
        p=code.program
        m,n,k=dims
        variants=dots(p,m,n,k) if p.root=='dot' else vectors(p,m,n)
        records=[]
        for v in variants:
            req=request(p,m,n,k,eps,v)
            key=key_of(req)
            records.append(dict(variant=v,profile=key,request=req))
        searches.append((ids,code,dims,eps,cost,extra,records))
    for depth in range(max((len(s[-1]) for s in searches),default=0)):
        for *_,records in searches:
            if depth>=len(records):continue
            row=records[depth]
            key=row['profile']
            req=row.pop('request')
            if key not in jobs and len(jobs)>=MAX_LOWERINGS:
                row['reject']='IR budget'
            else:jobs[key]=req
    elapsed=lower(jobs)
    audit=dict(lower_ns=elapsed,unique=len(jobs),profiles={key:dict(CACHE[key],request=req) for key,req in jobs.items()},regions=[])
    chosen={}
    for ids,code,dims,eps,cost,extra,records in searches:
        p=code.program
        m,n,k=dims
        candidates=[]
        for row in records:
            if 'reject' in row:continue
            est=CACHE[row['profile']]
            if 'ir' not in est:
                row['reject']='no IR'
                continue
            try:
                row['estimate']=phys.estimate(est['ir'],p,row['variant'],m,n,k,rates,cost)
            except ValueError as exc:
                row['reject']=str(exc)
        floor=phys.reference(records)
        for row in records:
            if 'reject' in row:continue
            est=CACHE[row['profile']]
            penalty,reason=phys.price(p,row['variant'],m,n,k,rates,cost,est['ir'],row['estimate'],floor,pricing)
            if reason:
                row['reject']=reason
                continue
            row.update(predicted_us=cost+extra+penalty,extra_us=penalty+extra)
            candidates.append(row)
        candidates.sort(key=lambda a:a['predicted_us'])
        best=next((a for a in candidates if not CACHE[a['profile']]['ir']['unknown']),None)
        retained=[]
        for row in candidates:
            ir=CACHE[row['profile']]['ir']
            if best and ir['unknown'] and row['predicted_us']>best['predicted_us']+rates.launch_us:
                row['reject']='fragmented DMA'
            elif (best and not best is row and not ir['sdnn'] and
                  ir.get('spill',0)>max(24,3*CACHE[best['profile']]['ir'].get('spill',0)) and
                  ir['cores']>=CACHE[best['profile']]['ir']['cores'] and
                  row['predicted_us']>best['predicted_us']+rates.launch_us):
                row['reject']='higher spill and coordination cost'
            elif retained and row['predicted_us']>1.3*retained[0]['predicted_us']+rates.launch_us:
                row['reject']='dominated cost'
            elif len(retained)>=2:
                row['reject']='bounded calibration'
            else:
                retained.append(row)
        if retained:
            chosen[ids]=retained
        audit['regions'].append(dict(nodes=ids,dims=dims,candidates=records))
    return chosen,audit

def serialize(program,selected,others,dims):
    ranked=[selected]+[r for r in others if r!=selected]
    return json.dumps([program.encode(),dims,[r['variant'] for r in ranked]],separators=(',',':'))

@lru_cache(maxsize=512)
def unpack(s):
    expr,dims,variants=json.loads(s)
    return decode(expr),tuple(dims),tuple((stage,tuple(tile)) for stage,tile in variants)

def authorized(p,plan,xs,dims):
    ref,variants=plan
    m,n,k=dims
    if tuple(ref[1:])!=(n,k):return []
    if p.root=='dot':
        legal=set(dots(p,m,n,k,(xs[0],xs[1].t())))
        return [v for v in variants if v in legal]
    legal=set(vectors(p,m,n))
    return [v for v in variants if v in legal]

