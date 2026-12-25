"""Compile the original Jina Triton kernel with clean FlagTree and record writeback layout."""
import os,sys,json,hashlib,re
from pathlib import Path
out=Path(sys.argv[1]); mode=sys.argv[2]
scalar=mode=='scalar'
out.mkdir(parents=True,exist_ok=True)
import triton,triton._C.libtriton as lt,triton.backends.xpu.compiler as xc
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton.compiler.compiler import get_cache_invalidating_env_vars
from triton.compiler.compiler import make_backend
from triton._C.libtriton import ir
from triton.backends import llvm19_toolchain as ll
import minimal_jit as m
assert list(triton.backends.backends)==['xpu']
target=GPUTarget('cuda',3,1)
attrs={(i,):[('tt.divisibility',16)] for i in range(4)}
sig=dict(zip(m.triton_unk__1.arg_names,['*fp32','*i64','*fp32','i32','i32']))
source=ASTSource(m.triton_unk__1,signature=sig,constexprs={'XBLOCK':128},attrs=attrs)
raw_options=dict(num_warps=8,num_stages=1,debug=True,sanitize_overflow=False,is_sdnn=False,grid=(2,1,1))
if scalar: raw_options['isCloseVectorization']=True
backend=make_backend(target)
opts=backend.parse_options(raw_options)
env_vars=get_cache_invalidating_env_vars()
metadata={'hash':hashlib.sha256(json.dumps(raw_options,sort_keys=True).encode()).hexdigest(),'target':target,**opts.__dict__,**env_vars,'triton_version':triton.__version__}
stages={}; backend.add_stages(stages,opts,source.language)
context=ir.context(); ir.load_dialects(context); backend.load_dialects(context)
codegen_fns=backend.get_codegen_implementation(opts); module_map=backend.get_module_map()
module=source.make_ir(target,opts,codegen_fns,module_map,context)
module=stages['ttir'](module,metadata)
(out/'ttir.mlir').write_text(module.str() if hasattr(module,'str') else str(module))
refine=getattr(backend,'refine_options_after_ttir',None)
if refine is not None and refine(module,opts):
    raw_options={**raw_options,**refine(module,opts)}
    opts=backend.parse_options(raw_options); metadata.update(opts.__dict__)
    stages={}; backend.add_stages(stages,opts,source.language)
xt=stages['ttxir'](module,metadata)
(out/'ttxir.mlir').write_text(xt.str() if hasattr(xt,'str') else str(xt))
llvm=stages['llir'](xt,metadata)
text=llvm._ir_for_lowering()
(out/'generated.llir').write_text(text)
obj=stages['elf'](llvm,metadata)
target_code=ll.downgrade_ir(text,'xpu')
(out/'final.target_ll').write_text(target_code)
flags=ll.llc_flags(xc._LLC_EXTRA,metadata)
args=(target_code,'xpu','xpu3-baidu-none-gnu','xpu3')
independent=ll.llir_to_object(*args,extra_args=flags)
assert obj==independent
asm=ll.llir_to_asm(*args,extra_args=flags)
(out/'replayed.asm').write_text(asm)
(out/'replayed.elf').write_bytes(obj)
image=stages['xpubin'](obj,metadata)
(out/'replayed.xpubin').write_bytes(image)
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def layout(f):
    s=f.read_text()
    defs=dict(re.findall(r'^  (%\d+) = (.*)$',s,re.M))
    stores=re.findall(r'^  store (float|<16 x float>) %\d+, ptr (%\d+)',s,re.M)
    first=stores[0][1]
    if len(stores)==2 and all(v=='<16 x float>' for v,p in stores):
        base=first;mode_l='vector'
        assert defs[stores[1][1]].startswith('getelementptr inbounds i8, ptr '+first+', i32 64,')
        offsets=list(range(0,128,4))
    else:
        assert len(stores)==4 and all(v=='float' for v,p in stores)
        mode_l='scalar'
        base,index=re.match(r'getelementptr float, ptr (%\d+), i32 (%\d+)',defs[first]).groups()
        step=re.match(r'phi i32 \[ 0, %\d+ \], \[ (%\d+),',defs[index])[1]
        assert re.match(r'add .*i32 '+index+', 1,',defs[step])
        assert 'icmp eq i32 '+step+', 8,' in s
        strides=[0]+[int(re.match('getelementptr i8, ptr '+first+r', i32 (\d+),',defs[p])[1]) for _,p in stores[1:]]
        offsets=[4*k+v for k in range(8) for v in strides]
    assert defs[base].startswith('alloca [32 x float]') and len(offsets)==32
    outside=sum(u<0 or u+4>128 for u in offsets)
    return dict(mode=mode_l,elements=len(offsets),outside=outside,unique_in_bounds=len(set(offsets)&set(range(0,128,4))),layout_sha256=sha(json.dumps(offsets).encode()),llvm_hash=sha(f.read_bytes()),offsets=offsets,source_lines=[n for n,l in enumerate(s.splitlines(),1) if re.match(r'^  store (float|<16 x float>) %',l)])
lay=layout(out/'final.target_ll')
rec=dict(kind=mode,source='minimal_jit.py',source_sha256=sha(Path(m.__file__).read_bytes()),offline=True,launches=0,commit='4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2',lib_sha256=sha(Path(lt.__file__).read_bytes()),compiler_sha256=sha(Path(xc.__file__).read_bytes()),options=raw_options,isCloseVectorization=opts.isCloseVectorization,layout=lay,bytes=len(obj),elf_sha256=sha(obj),xpubin_sha256=sha(image),llir_sha256=sha(text),files={p.name:sha(p.read_bytes()) for p in out.iterdir() if p.is_file() and p.name!='stage.json'})
(out/'stage.json').write_text(json.dumps(rec,indent=2))
print(json.dumps({k:rec[k] for k in ['kind','isCloseVectorization','bytes','elf_sha256','xpubin_sha256','llir_sha256']}))
print(json.dumps({k:lay[k] for k in ['mode','outside','unique_in_bounds','layout_sha256','source_lines']}))
