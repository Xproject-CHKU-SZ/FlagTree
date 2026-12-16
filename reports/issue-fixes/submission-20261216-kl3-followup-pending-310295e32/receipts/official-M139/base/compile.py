import ast,json,sys,os,hashlib,traceback,re
from scripts.log_archive import LogPath as Path
import triton,triton.language as tl
from triton.backends.compiler import GPUTarget
from triton.compiler import ASTSource
import triton._C.libtriton as lib
assert os.path.samefile(lib.__file__,os.environ["TRITON_LIB"])
assert os.environ["XPU_VISIBLE_DEVICES"]==os.environ["CUDA_VISIBLE_DEVICES"]==""
def load(p):
    t=ast.parse(p.read_text())
    t.body=[n for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef)) and not (isinstance(n,ast.FunctionDef)and n.name.startswith("test_"))]
    ns={"__file__":str(p.resolve()),"__name__":"offline_fixture"}
    exec(compile(t,str(p.resolve()),"exec"),ns)
    return ns
def digest(b):return hashlib.sha256(b).hexdigest()
out=[]
for case in json.loads(Path("plan.json").read_text()):
    p=Path(case["source"])
    assert digest(p.read_bytes())==case["sha"]
    dst=Path("obj")/str(case["id"]);dst.mkdir(exist_ok=True,parents=True)
    record=dict(id=case["id"],passed=False)
    try:
        fn=load(p)[case["kernel"]]
        params={k:getattr(tl,v[3:])if type(v)==str and v.startswith("tl.")else v for k,v in case["constexpr"].items()}
        names=[n for n in fn.arg_names if n not in params]
        sig=dict(zip(names,case["signature"].split(),strict=True))
        ts=ASTSource(fn,sig,constexprs=params,attrs={(i,):[("tt.divisibility",16)]for i,x in enumerate(sig.values())if x.startswith("*")})
        obj=triton.compile(ts,target=GPUTarget("cuda",3,1),options=case["options"])
        b=obj.asm["xpubin"];assert b
        (dst/"target.xpubin").write_bytes(b)
        record.update(passed=True,size=len(b),binary=digest(b))
    except Exception as e:
        trace=traceback.format_exc()
        print("CASE",case["id"],trace[-3600:],flush=True)
        record.update(error=str(e)[-500:])
    out.append(record)
    Path("results.json").write_text(json.dumps(out,indent=2))
