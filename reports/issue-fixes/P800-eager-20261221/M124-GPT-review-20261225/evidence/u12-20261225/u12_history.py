"""Replay the archived TTIR with the recorded compiler and old or U12 target selection."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from u12_replay import *
from types import SimpleNamespace
def prepare_hist():
    assert digest(oldbundle)==runtime["archive_sha256"]
    with tempfile.TemporaryDirectory(prefix="u12-history-") as d:
        root=Path(d)
        tri=root/"triton"
        shutil.copytree(build/"site/triton",tri,symlinks=True,ignore=lambda p,n:
            ["xpu"] if Path(p).name=="backends" else (["libtriton.so"] if Path(p).name=="_C" else []))
        backend=tri/"backends/xpu"
        assert backend.parent.resolve().is_relative_to(root.resolve()) and not backend.is_symlink()
        shutil.copytree(build/"site/triton/backends/xpu",backend,symlinks=True)
        for name in ("resource_context.py","launch_config.py"):
            path=backend/name
            assert not path.exists() and not path.is_symlink()
            shutil.copyfile(Path("third_party/xpu/backend")/name,path)
        dest=backend/"compiler.py"
        assert dest.resolve().is_relative_to(root.resolve()) and dest.stat().st_nlink==1
        assert digest(dest)==official["compiler_sha256"]
        subprocess.run(["patch","--batch","--fuzz=0",str(dest)],input=patch.read_bytes(),check=True)
        assert digest(dest)==read(out/"sources.json")["patched"]
        def get_init(text):
            return text.split("class XPUBackend(BaseBackend):\n",1)[1].split("        super().__init__(target)",1)[0]
        new=get_init(dest.read_text())
        names={"triton/_C/libtriton.so":"native_sha256","triton/backends/xpu/compiler.py":"compiler_sha256",
               "triton/backends/xpu/dma_pipeline.py":"dma_python_sha256","triton/backends/xpu/bin/xpu-dma-opt":"tool_sha256"}
        with tarfile.open(oldbundle,"r|gz") as tf:
            for e in tf:
                if e.name not in names: continue
                p=root/e.name
                assert p.resolve().is_relative_to(root.resolve()) and not p.is_symlink()
                assert not p.exists() or p.stat().st_nlink==1
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(tf.extractfile(e).read())
                p.chmod(0o755 if p.name=="xpu-dma-opt" else 0o644)
                assert digest(p)==runtime[names.pop(e.name)]
        assert not names
        orig=dest.read_text()
        for mode in ("recorded","u12"):
            if mode=="u12":
                dest.write_text(orig.replace(get_init(orig),new))
                assert get_init(dest.read_text())==new
            env=dict(PATH="/usr/bin:/bin",HOME=d,TMPDIR=d,TRITON_CACHE_DIR=str(root/mode),TRITON_BACKENDS_IN_TREE="1",
                    CUDA_VISIBLE_DEVICES="",XPU_VISIBLE_DEVICES="",FLAGTREE_BACKEND="xpu",OMP_NUM_THREADS="1",
                    LD_LIBRARY_PATH=str((build/"xtdk-llvm19-ubuntu2004_x86_64/lib").resolve())+":"+str(kit.resolve()/"lib"))
            subprocess.run([kit/"bin/python3.10","-IB",__file__,d,mode],env=env,timeout=95,check=True)
        assert digest(build/"site/triton/backends/xpu/compiler.py")==official["compiler_sha256"]

def one(path,mode):
    sys.path.insert(0,path)
    import triton,triton.backends.xpu.compiler as xc,triton.backends.xpu.driver as xd
    from triton._C import libtriton
    from triton.backends.compiler import GPUTarget
    from triton.compiler.compiler import make_backend
    assert digest(Path(libtriton.__file__))==runtime["native_sha256"]
    hist=read(old/"triton_unk__1.json")
    actual=GPUTarget(**hist["target"])
    class Device(xd.XPUDriver):
        def __init__(self): pass
        def get_current_target(self): return actual
    triton.runtime.driver.set_active(Device())
    xd._torch=SimpleNamespace(cuda=SimpleNamespace(is_available=lambda:True))
    backend=make_backend(GPUTarget("cuda",86,32))
    assert backend.target==actual
    assert make_backend(actual).target==actual
    ir=libtriton.ir
    context=ir.context()
    ir.load_dialects(context)
    backend.load_dialects(context)
    tt=old/"triton_unk__1.ttir"
    mod=ir.parse_mlir_module(str(tt),context)
    mod.context=context
    opts=backend.parse_options({k:(tuple(v) if isinstance(v,list) else v) for k,v in hist.items()
                                if k in xc.XPUOptions.__dataclass_fields__ and k not in ("extern_libs","arch")})
    diff=[k for k,v in opts.__dict__.items() if k in hist and k!="extern_libs" and json.loads(json.dumps(v))!=hist[k]]
    assert not diff,diff
    assert opts.arch==3 and not opts.isCloseVectorization
    meta=dict(hash=digest(tt),target=backend.target,**opts.__dict__,triton_version=triton.__version__)
    xt=backend.make_ttxir(mod,meta,opts)
    same_ttx=xt.str()==(old/"triton_unk__1.ttxir").read_text()
    print(mode,"arch",opts.arch,"ttxir",same_ttx,flush=True)
    llvm=backend.make_llir(xt,meta,opts)
    irtext=llvm._ir_for_lowering()
    elf=backend.make_elf(llvm,meta,opts)
    binary=backend.make_xpubin(elf,meta,opts)
    result=dict(mode=mode,recorded_ttir=digest(tt),native=digest(Path(libtriton.__file__)),compiler=digest(Path(xc.__file__)),
          recovered_target=str(backend.target),unchanged_options_except_library_paths=not diff,
          ttxir_equal=same_ttx,llvm_sha=sha(irtext.encode()),archive_llvm_sha=digest(old/"triton_unk__1.llir"),
          elf_equal=elf==(old/"triton_unk__1.elf").read_bytes(),xpubin_sha=sha(binary),
          expected_sha=digest(old/"triton_unk__1.xpubin"),xpubin_equal=binary==(old/"triton_unk__1.xpubin").read_bytes(),
          launches=0,auxiliary={f:digest(Path(path)/"triton/backends/xpu"/f) for f in ["resource_context.py","launch_config.py","driver.py"]})
    print(result,flush=True)
    (out/("archived-"+mode+".json")).write_text(json.dumps(result,indent=2)+"\n")
    (out/("archived-"+mode+".ll")).write_text(irtext)
    (out/("archived-"+mode+".xpubin")).write_bytes(binary)
    assert result["xpubin_equal"]
if __name__=="__main__":
    if len(sys.argv)==1: prepare_hist()
    else: one(*sys.argv[1:])
