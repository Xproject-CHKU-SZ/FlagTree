import ctypes as C
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

out=Path(sys.argv[1]); mode=sys.argv[2]; pci=sys.argv[3]; owner=Path(sys.argv[4]); cache=Path(sys.argv[5]); shared=Path(sys.argv[6])
out.mkdir(parents=True,exist_ok=True)
events=out/'stages.jsonl'
def log(stage,phase,**d):
    with events.open('a') as f:
        f.write(json.dumps(dict(stage=stage,phase=phase,monotonic_ns=time.monotonic_ns(),utc_ns=time.time_ns(),**d))+'\n'); f.flush();os.fsync(f.fileno())
def step(name,fun):
    log(name,'begin');x=fun();log(name,'end');return x
def sha(b):return hashlib.sha256(b).hexdigest()
lib=C.CDLL('libxpurt.so')
P=C.POINTER
for name,args in {'xpu_device_count':[P(C.c_int)],'xpu_device_list':[P(C.c_int)],'xpu_set_device':[C.c_int],'xpu_current_device':[P(C.c_int)],'xpu_device_get_attr':[P(C.c_uint64),C.c_int,C.c_int]}.items():
    fn=getattr(lib,name);fn.argtypes=args;fn.restype=C.c_int

def call(name,*args):
    rc=getattr(lib,name)(*args)
    if rc:raise RuntimeError((name,rc))
def address(device):
    val=C.c_uint64();call('xpu_device_get_attr',C.byref(val),0,device);v=val.value
    return f'{v>>16:04x}:{v>>8&255:02x}:{v>>3&31:02x}.{v&7:x}'
def actual():
    raw=C.c_int(-1);call('xpu_current_device',C.byref(raw));return {'raw':raw.value,'pci':address(raw.value)}
def inventory():
    n=C.c_int();call('xpu_device_count',C.byref(n));assert 0<n.value<=64
    ids=(C.c_int*n.value)();call('xpu_device_list',ids)
    return {int(i):address(int(i)) for i in ids}
def main():
    log('worker','begin',pid=os.getpid(),mode=mode,expected_pci=pci,environment={k:os.environ.get(k) for k in ('CUDA_VISIBLE_DEVICES','XPU_VISIBLE_DEVICES','TRITON_XPU_DEVICE','XPU_VISIBLE_DEVICE')})
    ids=step('read_xre_inventory',inventory);ordered=[k for k,v in ids.items() if v==pci];assert len(ordered)==1,ids
    physical=ordered[0];log('inventory','ok',raw_to_pci=ids,expected_raw=physical)
    if mode=='inventory':return
    step('explicit_xre_select',lambda:call('xpu_set_device',physical))
    log('xre_selected','ok',**actual()); assert actual()['pci']==pci
    import torch,triton
    torch.set_num_threads(1)
    n=step('torch_device_count',torch.cuda.device_count)
    # Kunlun CUDA compatibility accepts either one remapped logical ordinal
    # or physical ordinals when the runtime enumerates all devices.
    logical=0 if n==1 else physical
    os.environ['TRITON_XPU_DEVICE']=str(logical)
    step('torch_set_device',lambda:torch.cuda.set_device(logical))
    log('torch_selected','ok',device_count=n,torch_ordinal=torch.cuda.current_device(),**actual())
    assert actual()['pci']==pci,('torch_select',actual(),pci)
    sys.path.insert(0,str(owner))
    from test_plain_kl3_column_reduction import _column_reduce,_inputs
    from witness import ordinary_2d
    from triton.compiler.compiler import CompiledKernel
    from triton._C import libtriton
    libsha=sha(Path(libtriton.__file__).read_bytes())
    assert libsha=='abd34482b0f857b1a6cba5c97bfede5c6e31fa6bb4bacf0f6fb4d6155413e099'
    ctl=step('eager_control_H2D',lambda:torch.tensor([2.,-3.,6.],device='cpu').to(torch.device('cuda',logical)))
    ans=step('eager_control_add',lambda:ctl+1)
    step('eager_control_sync',lambda:torch.cuda.synchronize(logical));back=step('eager_control_D2H',lambda:ans.cpu().tolist())
    assert back==[3.,-2.,7.]
    log('control_verified','ok',values=back,**actual())
    for case in ['first_pytest','ordinary_8x1024']:
        if case=='first_pytest':
            r,c,g=8,128,3;host,pitch=_inputs(r,c,torch.float32,False,g);host=host.reshape(g,r,c);fn=_column_reduce;consts=[r,c,pitch,False]
        else:
            r,c,g=8,1024,128
            ix=torch.arange(g*r*c,dtype=torch.int64);host=((ix*31+ix//c*17+ix//13)%211-100).float().reshape(g,r,c);fn=ordinary_2d;consts=[2,r,c]
        ref=host.double().sum(1).reshape(-1)
        rawsha=sha(host.numpy().tobytes())
        if not (shared/(case+'.inputs')).exists() and mode=='create':(shared/(case+'.inputs')).write_bytes(host.numpy().tobytes())
        assert sha((shared/(case+'.inputs')).read_bytes())==rawsha
        host=torch.frombuffer(bytearray((shared/(case+'.inputs')).read_bytes()),dtype=torch.float32).reshape(g,r,c)
        log(case+'.host','ok',input_sha256=rawsha,shape=list(host.shape),native_sha256=libsha)
        x=step(case+'.H2D',lambda:host.to(torch.device('cuda',logical)))
        y=step(case+'.initialize_output',lambda:torch.full((g*c+64,),-12345.,device=torch.device('cuda',logical)))
        eager=step(case+'.eager',lambda:x.sum(dim=1,dtype=torch.float32))
        step(case+'.eager_sync',lambda:torch.cuda.synchronize(logical))
        eager_cpu=step(case+'.eager_D2H',lambda:eager.cpu().reshape(-1))
        assert torch.equal(eager_cpu.double(),ref)
        view=y[32:];args=(x,view,*consts)
        # Warmup returns an ASTSource and the exact hash while leaving device
        # module handles uninitialized; shared XPUBIN is loaded explicitly.
        k=step(case+'.warmup',lambda:fn.warmup(*args,grid=(g,),is_sdnn=False,num_warps=4,num_stages=1))
        manifest=shared/(case+'.manifest.json')
        if mode=='create':
            if case=='first_pytest':
                candidates=[p for p in cache.rglob('_column_reduce.json') if json.loads(p.read_text())['hash']==k.hash]
                assert len(candidates)==1,(k.hash,len(candidates))
                p=candidates[0]; group=json.loads((p.parent/'__grp___column_reduce.json').read_text())['child_paths']
                original_group=str(p.parent/'__grp___column_reduce.json')
            else:group=k.metadata_group;original_group='compiled_once_with_abd34482_in_this_control'
            chosen=Path(next(v for a,v in group.items() if a.endswith('.xpubin')));digest=sha(chosen.read_bytes())
            assert digest==sha(k.asm['xpubin'])
            manifest.write_text(json.dumps({'case':case,'original_group':original_group,'native_sha256':libsha,'hash':k.hash,'group':group,'xpubin':digest,'bytes':chosen.stat().st_size,'input_sha256':rawsha},indent=2))
            (shared/(case+'.xpubin')).write_bytes(chosen.read_bytes())
        m=json.loads(manifest.read_text());assert m['hash']==k.hash and m['xpubin']==sha(k.asm['xpubin']) and m['input_sha256']==rawsha
        group=dict(m['group']);key=next(a for a in group if a.endswith('.xpubin'));group[key]=str(shared/(case+'.xpubin'))
        fixed=step(case+'.read_fixed_group',lambda:CompiledKernel(k.src,group,m['hash']))
        assert sha(fixed.asm['xpubin'])==m['xpubin'];log(case+'.binary','ok',sha256=m['xpubin'],bytes=m['bytes'],original_group=m['original_group'])
        runner=step(case+'.load_binary',lambda:fixed[(g,1,1)])
        assert actual()['pci']==pci;log(case+'.prelaunch_identity','ok',torch_ordinal=torch.cuda.current_device(),triton_ordinal=triton.runtime.driver.active.get_current_device(),**actual())
        step(case+'.launch',lambda:runner(*args));step(case+'.sync',lambda:torch.cuda.synchronize(logical))
        got,after=step(case+'.D2H',lambda:(y.cpu(),x.cpu()))
        z=got[32:-32]
        checks=dict(outputs=z.numel(),wrong_vs_cpu_fp64=int((z.double()!=ref).sum()),wrong_vs_p800_eager_fp32=int((z!=eager_cpu).sum()),fp32_threshold_exceedances=int(((z-eager_cpu).abs()>.0003+.0003*eager_cpu.abs()).sum()),max_abs=float((z.double()-ref).abs().max()),guard_prefix=int((got[:32]!=-12345).sum()),guard_suffix=int((got[-32:]!=-12345).sum()),device_input_mismatches=int((after!=host).sum()),output_sha256=sha(z.numpy().tobytes()),**actual())
        assert not any(checks[k] for k in ['wrong_vs_cpu_fp64','wrong_vs_p800_eager_fp32','fp32_threshold_exceedances','guard_prefix','guard_suffix','device_input_mismatches'])
        log(case+'.numbers','ok',**checks)
    log('success','ok')
try:main()
except Exception:
    log('exception','error',traceback=traceback.format_exc());raise
