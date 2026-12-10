import json,sys,math,statistics,hashlib
from pathlib import Path
import torch,triton
import triton.language as tl
from triton.compiler.compiler import CompiledKernel
from triton._C import libtriton

@triton.jit
def ordinary_2d(a,b, MODE:tl.constexpr, R:tl.constexpr, C:tl.constexpr):
    pid=tl.program_id(0)
    r=tl.arange(0,R)
    c=tl.arange(0,C)
    values=tl.load(a+(pid*R+r[:,None])*C+c[None,:])
    if MODE==0:
        tl.store(b+(pid*R+r[:,None])*C+c[None,:],values*2.0+3.0)
    elif MODE==1:
        tl.store(b+pid*R+r,tl.sum(values,1))
    else:
        tl.store(b+pid*C+c,tl.sum(values,0))

def operands(r,c):
    # Exactly representable FP32 operations and reductions, with a separate guard.
    n=1048576; ntiles=n//(r*c)
    ix=torch.arange(n,dtype=torch.int64)
    host=((ix*31+ix//c*17+ix//13)%211-100).float().reshape(ntiles,r,c)
    return host, host.cuda(), ntiles

def digest(data):return hashlib.sha256(data).hexdigest()
def write(f,x):f.write_text(json.dumps(x,indent=2))
names=['pointwise','last_axis_sum','axis0_sum']
def bench(work,arm):
    torch.manual_seed(61);torch.set_num_threads(1)
    records={}
    detail={'samples':24,'launches_per_event':8,'warmup_per_binary':8,'dtype':'FP32','input_elements':1048576,'control_runner_native':str(Path(libtriton.__file__).resolve()),'cases':records}
    for r,c in [(8,128),(8,1024),(16,64),(32,128)]:
        host,x,g=operands(r,c)
        for mode,name in enumerate(names):
            key=f'{name}_{r}x{c}';ref=[host*2+3,host.sum(dim=2),host.sum(dim=1)][mode].flatten()
            guard=32;y=torch.empty(ref.numel()+2*guard,device='cuda',dtype=torch.float32);args=(x,y[guard:],mode,r,c)
            if arm=='both':
                failed={label:json.loads((work/(label+'-kernels.json')).read_text())[key]['error'] for label in ['base','candidate'] if 'error' in json.loads((work/(label+'-kernels.json')).read_text())[key]}
                if failed:
                    records[key]={'compile_errors':failed};write(work/'pair-results.json',detail);continue
            try:
                kernel=ordinary_2d.warmup(*args,grid=(g,),is_sdnn=False,num_warps=4,num_stages=1)
            except Exception as exc:
                records[key]={'error':str(exc)[-1200:]};continue
            if arm!='both':
                records[key]={'group':{k:str(v) for k,v in kernel.metadata_group.items()},'hash':kernel.hash,'xpubin':digest(kernel.asm['xpubin']),'native':str(Path(libtriton.__file__).resolve())}
                continue
            runners={}
            hashes={}
            errs={}
            for label in ['base','candidate']:
                info=json.loads((work/(label+'-kernels.json')).read_text())[key]
                compiled=CompiledKernel(kernel.src,info['group'],info['hash'])
                hashes[label]=digest(compiled.asm['xpubin']);assert hashes[label]==info['xpubin']
                runner=compiled[(g,1,1)];y.fill_(-12345.);runner(*args);data=y.cpu()
                errs[label]={'bad':int((data[guard:-guard]!=ref).sum()),'max_abs':float((data[guard:-guard]-ref).abs().max()),'bad_guard':int((data[:guard]!=-12345.).sum()+(data[-guard:]!=-12345.).sum()),'numel':ref.numel()}
                runners[label]=(compiled,runner)
            for _ in range(8):
                for label in runners:runners[label][1](*args)
            torch.cuda.synchronize()
            times={'base':[],'candidate':[]}
            for outer in range(24):
                order=['base','candidate'] if outer%2==0 else ['candidate','base']
                for label in order:
                    start=torch.cuda.Event(enable_timing=True);end=torch.cuda.Event(enable_timing=True)
                    start.record()
                    for _ in range(8):runners[label][1](*args)
                    end.record();end.synchronize()
                    times[label].append(start.elapsed_time(end)*1000/8)
            def dist(a):
                b=sorted(a)
                return dict(min=b[0],p10=b[2],median=statistics.median(b),p90=b[-3],max=b[-1])
            change=[(b/a-1)*100 for a,b in zip(times['base'],times['candidate'])]
            records[key]={'outputs':errs,'xpubin':hashes,'same_binary':len(set(hashes.values()))==1,'us_per_launch':times,'us_stats':{k:dist(t) for k,t in times.items()},'paired_delta_pct':dist(change),'candidate_faster_pairs':sum(b<a for a,b in zip(times['base'],times['candidate']))}
            write(work/'pair-results.json',detail)
    if arm!='both':write(work/(arm+'-kernels.json'),records)
    print(arm, list(records),flush=True)
if __name__=='__main__':bench(Path(sys.argv[1]),sys.argv[2])
