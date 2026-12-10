from pathlib import Path
import json,sys,statistics,hashlib
import torch
from triton.compiler.compiler import CompiledKernel
from witness import ordinary_2d

def stats(arr):
    order=sorted(arr)
    return {'min':order[0],'p10':order[2],'median':statistics.median(arr),'p90':order[-3],'max':order[-1]}
def do(work):
    arms={n:json.loads((work/(n+'-original.json')).read_text()) for n in ['base','candidate']}
    rec={};summary={'pairs_or_samples':24,'warmup_launches':8,'launches_per_event':8,'scope':'same P800 card and process, same input addresses and kernel launch function; device event time per launch in us','cases':rec}
    for key in arms['candidate']:
        (r,c), name = (list(map(int,key.split('_')[0].split('x'))), key.split('_')[1])
        mode={'rows':1,'columns':2,'pointwise':0}[name];g=1048576//(r*c)
        ix=torch.arange(g*r*c,dtype=torch.int64);host=((ix*31+ix//c*17+ix//13)%211-100).float().reshape(g,r,c)
        x=host.cuda();ref=[host*2+3,host.sum(2),host.sum(1)][mode].flatten()
        y=torch.full((len(ref)+64,),-12345.,device='cuda');args=(x,y[32:],mode,r,c)
        orig=arms['candidate'][key]
        if 'error' in orig:rec[key]={'candidate_compile_error':orig['error']};continue
        k=ordinary_2d.warmup(*args,grid=(g,),is_sdnn=False,num_warps=4,num_stages=1)
        report={};runners={};times={}
        for arm,info in arms.items():
            saved=info[key]
            if 'error' in saved:report[arm]={'compile_error':saved['error']};continue
            tested=CompiledKernel(k.src,saved['group'],saved['hash']);runner=tested[(g,1,1)]
            sha=hashlib.sha256(tested.asm['xpubin']).hexdigest();assert sha==saved['xpubin']
            y.fill_(-12345.);runner(*args);out=y.cpu()
            checks={'wrong':int((out[32:-32]!=ref).sum()),'guards':int((out[:32]!=-12345).sum()+(out[-32:]!=-12345).sum())}
            assert checks=={'wrong':0,'guards':0},(key,arm,checks)
            runners[arm]=(runner,tested);times[arm]=[];report[arm]={**checks,'bytes':len(tested.asm['xpubin']),'sha256':sha}
        for _ in range(8):
            for runner,_ in runners.values():runner(*args)
        torch.cuda.synchronize()
        for it in range(24):
            for arm in (list(runners) if it%2==0 else list(reversed(runners))):
                start=torch.cuda.Event(enable_timing=True);end=torch.cuda.Event(enable_timing=True)
                start.record()
                for _ in range(8):runners[arm][0](*args)
                end.record();end.synchronize()
                times[arm].append(start.elapsed_time(end)*1000/8)
        for arm,seq in times.items():
            report[arm].update(samples_us=seq,distribution_us=stats(seq))
        if len(times)==2:
            report['paired_change_percent']=stats([(b/a-1)*100 for a,b in zip(times['base'],times['candidate'])]);report['same_binary']=report['base']['sha256']==report['candidate']['sha256']
        rec[key]=report
        (work/'timings.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    torch.set_num_threads(1);do(Path(sys.argv[1]))
