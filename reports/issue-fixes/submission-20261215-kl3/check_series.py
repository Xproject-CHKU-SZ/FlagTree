"""Verify the packaged patches against a local checkout without changing its index, objects or working tree."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
try:
    from scripts.log_archive import LogPath as Path
except ImportError:
    from pathlib import Path

def main():
    p=argparse.ArgumentParser(description="核对离线提交包的补丁、应用顺序与 Git 树")
    p.add_argument("--repo",required=True,help="本地 FlagTree-official 仓库路径")
    p.add_argument("--series",nargs="+",help="可选，指定清单中的一个或多个组合")
    args=p.parse_args()
    folder=Path(__file__).resolve().parent
    info=json.loads((folder/"evidence"/"compatibility.json").read_text(encoding="utf-8"))
    selected=args.series or list(info["checks"])
    invalid=set(selected)-set(info["checks"])
    if invalid:p.error("未知组合 "+", ".join(sorted(invalid)))
    git=["git","-C",str(Path(args.repo).resolve())]
    env={k:v for k,v in os.environ.items() if k not in ("GIT_DIR","GIT_WORK_TREE","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES")}
    env.update(GIT_NO_LAZY_FETCH="1",GIT_OPTIONAL_LOCKS="0",GIT_NO_REPLACE_OBJECTS="1")
    def run(*argv):
        return subprocess.check_output(git+list(argv),env=env).decode().strip()
    source=run("rev-parse","--path-format=absolute","--git-path","objects")
    base=run("rev-parse","--verify",info["base"]+"^{commit}")
    if base!=info["base"]:raise ValueError("基线不匹配")
    patches={}
    for name,digest in info["patches"].items():
        path=(folder/"patches"/name).resolve()
        if (folder/"patches") not in path.parents:raise ValueError(name)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError("补丁内容不匹配 "+name)
        patches[name]=str(path)
    with tempfile.TemporaryDirectory(prefix="flagtree-check-") as tmp:
        objects=Path(tmp)/"objects"
        objects.mkdir()
        env.update(GIT_INDEX_FILE=str(Path(tmp)/"index"),GIT_OBJECT_DIRECTORY=str(objects),GIT_ALTERNATE_OBJECT_DIRECTORIES=source)
        for key in selected:
            spec=info["checks"][key]
            run("read-tree",base)
            for patch in spec["series"]:
                run("apply","--cached","--check","--whitespace=error-all",patches[patch])
                run("apply","--cached","--whitespace=error-all",patches[patch])
            actual=run("write-tree")
            if actual!=spec["tree"]:raise ValueError(key+" 树不匹配 "+actual)
            print(key,actual)
    print(f"已通过 {len(selected)} 种组合，补丁哈希校验 {len(patches)} 份。此检查不编译或使用设备。")
if __name__=="__main__":
    main()
