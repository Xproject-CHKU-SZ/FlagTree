"""Compile only the LoadStore hunk in PR 2044 and reuse the rest of the official objects."""
import shlex
from u12_replay import *
cpp=Path("third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp")
diff=Path("reports/issue-fixes/pr-review-20261217-kl3-310295e32/2044/full.patch")
original=(build/"main"/cpp).resolve()
assert digest(original)==digest(up/"FlagTree"/cpp)
hunk="diff --git "+next(t for t in diff.read_text().split("diff --git ") if t.startswith("a/"+str(cpp)+" "))
root=(build/"build").resolve()
folder=base/"u12-cpp"
folder.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix="m124-native-") as scratch:
    tmp=Path(scratch)
    src=tmp/cpp.name
    src.write_bytes(original.read_bytes())
    subprocess.run(["patch","--batch","--fuzz=0",str(src)],input=hunk.encode(),check=True)
    cmds=subprocess.check_output([kit/"bin/ninja","-C",root,"-t","commands","libtriton.so"],text=True)
    cc,link=[shlex.split(l) for l in cmds.splitlines() if "TritonXPUToLLVM" in l and cpp.name in l]
    assert Path(cc[-1]).resolve()==original
    assert link[:2]==[":","&&"] and link[-2:]==["&&",":"]
    link=link[2:-2]
    obj=cc[cc.index("-o")+1]
    assert link.count(obj)==1 and link[link.index("-o")+1]=="libtriton.so"
    newobj=str(tmp/"candidate.o")
    for flag in ["-o","-MT","-MF"]:
        cc[cc.index(flag)+1]=newobj+(".d" if flag=="-MF" else "")
    cc[-1]=str(src)
    cc[1:1]=["-iquote",str(original.parent)]
    lib=tmp/"libtriton.so"
    link[link.index("-o")+1]=str(lib)
    link[link.index(obj)]=newobj
    print("compiling single TU",original,sha(hunk.encode()),flush=True)
    env=dict(PATH=str((kit/"bin").resolve())+":/usr/bin:/bin",
             HOME=str(tmp),TMPDIR=str(tmp),LIBRARY_PATH=str((kit.parent/"liblinks").resolve()),
             LD_LIBRARY_PATH=str((build/"xtdk-llvm19-ubuntu2004_x86_64/lib").resolve()))
    for cmd in (cc,link):
        subprocess.run(cmd,env=env,cwd=root,timeout=240,check=True)
        print("built",cmd[cmd.index("-o")+1],flush=True)
    assert digest(root/"libtriton.so")==official["native_sha256"]
    (folder/"build.json").write_text(json.dumps(dict(original=digest(original),hunk=sha(hunk.encode()),
        patched=digest(src),object_file=obj,native=digest(lib),baseline=official["native_sha256"]),indent=2)+"\n")
    subprocess.run([sys.executable,"-B",str(base/"u12_replay.py")],check=True,timeout=180,
                   env=dict(os.environ,M124_CPP_LIB=str(lib)))
