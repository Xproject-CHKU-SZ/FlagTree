"""CPU-only replay of recorded P800 targets. No device or kernel launch."""
import hashlib, json, os, resource, shutil, subprocess, sys, tarfile, tempfile, types
sys.path.insert(0, os.getcwd())
from scripts.log_archive import LogPath as Path
resource.setrlimit(resource.RLIMIT_CORE, (0,0))
assert __debug__ and not list(Path("/dev").glob("xpu*"))
base = Path(__file__).resolve().parent
override=os.environ.get("M124_CPP_LIB")
out = base/("u12-cpp" if override else "u12")
up = Path("work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225")
build = up/"xpu-build"
kit = Path("work/2026-11-05/build/conda")
runs = Path("review-local/f06-all-models-20261119/results")
now = Path("review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925")
cache = now/"attention-cache"
before = runs/"4d878f30dd28723fd736-float32-1798104225719888009"
old = before/"vendor-code"
oldbundle = runs.parent/"continuation-20261125/compiler-c7011af2ad01e236.tar.gz"
pack = Path("reports/issue-fixes/P800-eager-20261221/M124-GPT-review-20261225/evidence")
patch = Path("reports/issue-fixes/submission-20261216-kl3-ready-310295e32/patches/U12.patch")
official = json.loads((up/"verified-build.json").read_bytes())
runtime = json.loads((pack/"historical-failure/historical-launch.json").read_bytes())["runtime"]
def sha(b):
    return hashlib.sha256(b).hexdigest()
def digest(p):
    return sha(p.read_bytes())
def read(p):
    return json.loads(p.read_bytes())
def prepare():
    out.mkdir(exist_ok=True)
    assert patch.read_bytes()==Path("reports/issue-fixes/pr-review-20261217-kl3-310295e32/2034/full.patch").read_bytes()
    assert digest(oldbundle)==runtime["archive_sha256"]
    with tarfile.open(oldbundle, "r|gz") as tf:
        for e in tf:
            if e.name=="triton/backends/xpu/compiler.py":
                data=tf.extractfile(e).read()
                assert sha(data)==runtime["compiler_sha256"]
                (out/"history-init.txt").write_text(data.decode().split("class XPUBackend(")[1].split("@staticmethod")[0])
                break
    hist=read(old/"triton_unk__1.json")
    src=next((cache/"torchinductor_cache_dir/ys").glob("*.py"))
    assert digest(src)==read(base/"prior-cache-check.json")["kernel_sha256"]
    im=[read(p/"before.json")["container_image"] for p in (before,runs/read(base/"prior-cache-check.json")["label"],now)]
    assert len(set(im))==1
    info=dict(image=im[0],patch_sha256=digest(patch),original=official["compiler_sha256"],
              native=official["native_sha256"],hist_target=hist["target"],hist_arch=hist["arch"],
              hist_native=runtime["native_sha256"],hist_archive=digest(oldbundle),hist_compiler=runtime["compiler_sha256"],
              kernel=digest(src),source=str(src))
    print(info,flush=True)
    with tempfile.TemporaryDirectory(prefix="m124-u12-") as tmp:
        tmp=Path(tmp)
        site=tmp/"site"
        shutil.copytree(build/"site/triton",site/"triton",symlinks=True,
            ignore=lambda p,n: ["xpu"] if Path(p).name=="backends" else [])
        targetdir=site/"triton/backends/xpu"
        assert targetdir.parent.resolve().is_relative_to(tmp.resolve()) and not targetdir.is_symlink()
        shutil.copytree(build/"site/triton/backends/xpu",targetdir,symlinks=True)
        dest=targetdir/"compiler.py"
        assert dest.resolve().is_relative_to(tmp.resolve()) and dest.stat().st_nlink==1
        assert not dest.is_symlink() and digest(dest)==official["compiler_sha256"]
        native=site/"triton/_C/libtriton.so"
        assert digest(native)==official["native_sha256"]
        if override:
            assert native.is_symlink() and native.parent.resolve().is_relative_to(tmp.resolve())
            assert digest(Path(override))==read(out/"build.json")["native"]
            native.unlink()
            native.symlink_to(override)
            info["native"]=digest(native)
        subprocess.run(["patch","--batch","--fuzz=0",str(dest)],input=patch.read_bytes(),check=True)
        info["patched"]=digest(dest)
        (out/"sources.json").write_text(json.dumps(info,indent=2)+"\n")
        helper=(up/"direct-jit/minimal_jit.py").read_text()
        (tmp/"op.py").write_text(helper.split("@triton.jit\ndef triton_unk__1")[0]+
            src.read_text()[src.read_text().index("@triton.jit\ndef triton_per__0"):]+
            "\n"+helper[helper.index("@triton.jit\ndef triton_unk__1"):].split("\nGRID")[0])
        env=dict(HOME=str(tmp),TMPDIR=str(tmp),PATH="/usr/bin:/bin",OMP_NUM_THREADS="1",
                 TRITON_CACHE_DIR=str(tmp/"cache"),TRITON_ALWAYS_COMPILE="1",TRITON_BACKENDS_IN_TREE="1",
                 CUDA_VISIBLE_DEVICES="",XPU_VISIBLE_DEVICES="",FLAGTREE_BACKEND="xpu",
                 LD_LIBRARY_PATH=str((build/"xtdk-llvm19-ubuntu2004_x86_64/lib").resolve())+":"+str(kit.resolve()/"lib"))
        if override: env["M124_CPP_LIB"]=override
        subprocess.run([kit/"bin/python3.10","-IB",__file__,str(tmp)],env=env,timeout=135,check=True)
        assert digest(build/"site/triton/backends/xpu/compiler.py")==official["compiler_sha256"]

def replay(tmp):
    sys.path[:0]=[str(tmp/"site"),str(tmp)]
    import triton, op
    from triton.backends.compiler import GPUTarget
    import triton.backends.xpu.compiler as xc
    import triton.backends.xpu.driver as xd
    from triton.compiler import ASTSource
    assert digest(Path(xc.__file__))==read(out/"sources.json")["patched"]
    srcdev=read(next((cache/"triton_cache_dir").glob("IIL*/triton_per__0.json")))
    facade=GPUTarget(**srcdev["target"])
    actual=GPUTarget(**read(old/"triton_unk__1.json")["target"])
    assert (facade.arch,facade.warp_size,actual.arch,actual.warp_size)==(86,32,3,1)
    B=xc.XPUBackend
    # Only the device query and availability are simulated. U12 code itself is unchanged.
    class RecordedDevice(xd.XPUDriver):
        def __init__(self): pass
        def get_current_target(self): return actual
    triton.runtime.driver.set_active(RecordedDevice())
    xd._torch=types.SimpleNamespace(cuda=types.SimpleNamespace(is_available=lambda:False))
    assert B(facade).target==facade
    xd._torch.cuda.is_available=lambda:True
    assert B(facade).target==actual and B(actual).target==actual
    print("Availability false ->",facade,"true ->",B(facade).target,"native ->",B(actual).target,flush=True)
    ttx=B.make_ttxir
    llir=B.make_llir
    def collect_ttx(*args):
        m=ttx(*args)
        def visit(o):
            if o.get_name()=="triton_xpu.store":
                row["stores"].append(str(o.get_operand(1).get_type()))
        m.walk(visit)
        return m
    def collect_llir(*args):
        m=llir(*args)
        ll=xc.llvm19_toolchain.downgrade_ir(m._ir_for_lowering(),"xpu")
        (out/(key+".ll")).write_text(ll)
        return m
    B.make_ttxir=staticmethod(collect_ttx)
    B.make_llir=staticmethod(collect_llir)
    found={digest(a):a.parent.name for a in (cache/"triton_cache_dir").glob("*/triton_per__0.xpubin")}
    results=[]
    for flavor,fn in (("model",op.triton_per__0),("history",op.triton_unk__1)):
        for xb,nw,scalar in [(128,8,False),(32,4,False),(8,2,False),(1,2,False),(128,8,True)]:
            key=flavor+str(xb)+("-forced" if scalar else "")
            row=dict(key=key,stores=[],xb=xb,nw=nw,forced=scalar)
            typesig=["*fp32","*fp32" if flavor=="model" else "*i64","*fp32","i32","i32","constexpr"]
            ast=ASTSource(fn,signature=dict(zip(fn.arg_names,typesig)),constexprs={"XBLOCK":xb},
                          attrs={(i,):[["tt.divisibility",16]] for i in range(4)})
            k=triton.compile(ast,target=facade,options=dict(num_warps=nw,num_stages=1,debug=True,
                grid=(1,1,1),sanitize_overflow=False,is_sdnn=False,isCloseVectorization=scalar))
            assert k.metadata.arch==k.metadata.xpu_arch==3
            b=k.asm["xpubin"]
            (out/(key+".xpubin")).write_bytes(b)
            row.update(arch=k.metadata.arch,sha=sha(b),cached=found.get(sha(b)),hist_equal=sha(b)==digest(old/"triton_unk__1.xpubin"))
            print(row,flush=True)
            results.append(row)
    from triton._C import libtriton
    assert digest(Path(libtriton.__file__))==read(out/"sources.json")["native"]
    backend=B(facade)
    for stage in ("ttir","ttxir"):
        key="from-"+stage
        row=dict(key=key,stores=[],xb=128,nw=8,forced=False)
        ctx=libtriton.ir.context()
        libtriton.ir.load_dialects(ctx)
        backend.load_dialects(ctx)
        opts=backend.parse_options(dict(num_warps=8,num_stages=1,debug=True,grid=(1,1,1),
                                  sanitize_overflow=False,is_sdnn=False,isCloseVectorization=False))
        hist=read(old/"triton_unk__1.json")
        diff=[k for k,v in opts.__dict__.items() if k in hist and k!="extern_libs" and json.loads(json.dumps(v))!=hist[k]]
        assert not diff,diff
        meta=dict(hash=digest(old/("triton_unk__1."+stage)),target=actual,**opts.__dict__,triton_version=triton.__version__)
        def parse(name):
            m=libtriton.ir.parse_mlir_module(str(old/("triton_unk__1."+name)),ctx)
            m.context=ctx
            return m
        mod=backend.make_ttxir(parse("ttir"),meta,opts)
        if stage=="ttxir":
            mod=parse("ttxir")
            row["stores"]=[]
            def store(op):
                if op.get_name()=="triton_xpu.store":
                    row["stores"].append(str(op.get_operand(1).get_type()))
            mod.walk(store)
        ll=backend.make_llir(mod,meta,opts)
        elf=backend.make_elf(ll,meta,opts)
        b=backend.make_xpubin(elf,meta,opts)
        (out/(key+".xpubin")).write_bytes(b)
        row.update(arch=opts.arch,sha=sha(b),cached=found.get(sha(b)),hist_equal=sha(b)==digest(old/"triton_unk__1.xpubin"))
        print(key,sha(b),flush=True)
        results.append(row)
    assert results[-2]["sha"]==results[5]["sha"]
    (out/"rebuild.json").write_text(json.dumps(results,indent=2)+"\n")
    if not override:
        assert set(r["cached"] for r in results[:4])==set(found.values())
if __name__=="__main__":
    if len(sys.argv)==1: prepare()
    else: replay(Path(sys.argv[1]))
