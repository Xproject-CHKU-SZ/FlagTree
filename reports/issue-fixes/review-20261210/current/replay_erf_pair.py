"""Usage: python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE RESULT_JSON"""
import sys,torch,triton,json,statistics,hashlib
import triton.language as tl
from pathlib import Path
from torch._inductor.runtime.triton_helpers import libdevice
@triton.jit
def erf_kernel(X,Y,N:tl.constexpr,WIDTH:tl.constexpr):
 i=tl.program_id(0)*WIDTH+tl.arange(0,WIDTH)
 val=tl.load(X+i,i<N,0.)
 tl.store(Y+i,libdevice.erf(val),i<N)
def main():
 baseline, candidate, output = map(Path, sys.argv[1:4]);n=65536
 x=torch.linspace(-6.,6.,n,device='cpu',dtype=torch.float32);ref=x.double().erf();a=x.cuda()
 libs=[baseline.resolve(),candidate.resolve()]
 opts=[{'extern_libs':{'libdevice':str(f)},'is_sdnn':False,'num_warps':8,'num_stages':1} for f in libs]
 outs=[torch.empty_like(a),torch.empty_like(a)]
 def call(j):return erf_kernel[(n//64,)](a,outs[j],n,64,**opts[j])
 kernels=[call(i) for i in range(2)];torch.cuda.synchronize()
 # Directly launch the two compiled kernels on the same stream in balanced order.
 for _ in range(5):
  for j in (0,1):call(j)
 torch.cuda.synchronize();times=[[],[]]
 for r in range(20):
  for j in ([0,1] if r%2==0 else [1,0]):
   start=torch.cuda.Event(enable_timing=True);stop=torch.cuda.Event(enable_timing=True)
   start.record();call(j);stop.record();stop.synchronize();times[j].append(start.elapsed_time(stop)*1000)
 out={'case':'M139','scope':'65,536 FP32 values, single scalar-erf kernel, same process, separate cluster bitcode only','n':n,'warmups_per_arm':5,'paired_rounds':20,'microseconds':times,'median_us':[statistics.median(v) for v in times],'candidate_faster_pairs':sum(b<a for a,b in zip(*times)),'max_abs_vs_cpu_fp64':[(y.cpu().double()-ref).abs().max().item() for y in outs],'libdevice_sha256':[hashlib.sha256(f.read_bytes()).hexdigest() for f in libs],'compiled_bin_sha':[hashlib.sha256(k.asm['xpubin']).hexdigest() for k in kernels]}
 assert all(q<6e-7 for q in out['max_abs_vs_cpu_fp64']);output.write_text(json.dumps(out,indent=2));print(out['median_us'])
if __name__=='__main__':main()
