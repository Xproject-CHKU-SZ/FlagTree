"""Repeat a recorded Jina compilation offline. No accelerator context or launches."""
import os,sys,json,hashlib,resource,shutil
from scripts.log_archive import LogPath as Path
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
assert not list(Path('/dev').glob('xpu*'))
assert not os.getenv('XPU_VISIBLE_DEVICES') and not os.getenv('CUDA_VISIBLE_DEVICES')
out=Path(sys.argv[1]);kind=sys.argv[2];raw=Path(sys.argv[3])
d=out.parent.parent.parent;u=d.parent
def read(f):return json.loads(f.read_bytes())
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
h=read(d/'historical-input.json');old=read(raw/'triton_unk__1.json')
proof=read(u/'verified-build.json')
assert proof['commit']==h['commit'] and not proof['patches'] and proof['export_differences']==0
if (raw/'triton_unk__1.text.bin').is_file():assert digest(raw/'triton_unk__1.text.bin')==h['historical_executable']
else:assert read(raw/'driver-match.json')['label']==h['prior_label'] and raw==Path(h['wrapper']).parent
assert digest(raw/'triton_unk__1.xpubin')==h['historical_binary']
assert digest(Path(h['wrapper']))==h['wrapper_sha256']
assert digest(d/'jit_kernel.py')==h['entry_sha256']
src_hash=read(Path(read(d/'main-selected.json')['folder'])/'model/source-sha256.json')
assert all(digest(d/k)==v for k,v in src_hash.items())
import triton,triton.backends.xpu.compiler as xc
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
from triton._C import libtriton
import minimal_jit as m
assert list(triton.backends.backends)==['xpu']
assert digest(Path(libtriton.__file__))==proof['native_sha256']==h['upstream_native_sha256']
assert digest(Path(xc.__file__))==h['upstream_compiler_sha256']
assert Path(libtriton.__file__).resolve()==(u/'xpu-build/build/libtriton.so').resolve()==(u/'xpu-build/site/triton/_C/libtriton.so').resolve()
target=GPUTarget('cuda',3,1)
attrs={(i,):[('tt.divisibility',16)]for i in range(4)}
sig=dict(zip(m.triton_unk__1.arg_names,['*fp32','*i64','*fp32','i32','i32']))
from triton.compiler.compiler import IRSource,make_backend
from triton._C.libtriton import ir
from triton.backends import llvm19_toolchain as ll
assert kind in ('ttir','ttxir','llir','scalar-regression')
backend=make_backend(target)
context=ir.context()
source=IRSource(str(raw/'triton_unk__1.ttir'),context,backend)
opts=backend.parse_options(dict(num_warps=h['num_warps'],num_stages=h['num_stages'],debug=h['debug'],sanitize_overflow=h['sanitize_overflow'],grid=tuple(old['grid']),is_sdnn=old['is_sdnn'],isCloseVectorization=kind=='scalar-regression'))
meta={'hash':digest(raw/'triton_unk__1.ttir'),'target':target,**opts.__dict__,'triton_version':triton.__version__}
diff={key:[v,old[key]]for key,v in opts.__dict__.items() if key in old and key!='extern_libs' and json.loads(json.dumps(v))!=old[key]}
assert (set(diff)=={'isCloseVectorization'} if kind=='scalar-regression' else not diff),diff
stages={}
backend.add_stages(stages,opts,source.language)
if kind!='llir':
 tt=source.make_ir(target,opts,backend.get_codegen_implementation(opts),backend.get_module_map(),context)
 xt=stages['ttxir'](tt,meta)
 if kind=='ttxir':
  xt=ir.parse_mlir_module(str(raw/'triton_unk__1.ttxir'),context)
  xt.context=context
 dump=xt.str_nodebug() if hasattr(xt,'str_nodebug') else None
 if not dump:dump=xt.str() or str(xt)
 if dump and 'module' in dump:(out/'intermediate.mlir').write_text(dump)
 llvm=stages['llir'](xt,meta)
 text=llvm._ir_for_lowering()
 (out/'generated.llir').write_text(text)
 obj=stages['elf'](llvm,meta)
else:
 text=(raw/'triton_unk__1.llir').read_text()
 meta.update(name=h['name'],shared=old['shared'])
target_code=ll.downgrade_ir(text,'xpu')
(out/'final.target_ll').write_text(target_code)
flags=ll.llc_flags(xc._LLC_EXTRA,meta)
args=(target_code,'xpu','xpu3-baidu-none-gnu','xpu3')
asm=ll.llir_to_asm(*args,extra_args=flags)
independent=ll.llir_to_object(*args,extra_args=flags)
if kind!='llir':assert obj==independent
else:obj=independent
(out/'replayed.asm').write_text(asm)
(out/'replayed.elf').write_bytes(obj)
device_image=stages['xpubin'](obj,meta)
(out/'replayed.xpubin').write_bytes(device_image)
result=dict(input_dir=str(raw),kind=kind,offline=True,launches=0,commit=proof['commit'],lib=proof['native_sha256'],input_sha=digest(raw/('triton_unk__1.'+('ttir'if kind=='scalar-regression'else kind))),changes=diff,shared=meta.get('shared'),files={p.name:digest(p) for p in out.iterdir() if p.is_file()and p.name!='stage.json'})
(out/'stage.json').write_text(json.dumps(result,indent=2))
print(kind,len(obj),len(device_image),digest(out/'replayed.xpubin')[:20])