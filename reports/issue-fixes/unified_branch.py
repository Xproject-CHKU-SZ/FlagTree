"""Refresh the unified branch ledger from Git, verified PR replay, builds and the issue index."""
import argparse
import collections
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path as LocalPath

ROOT = LocalPath(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.log_archive import LogPath as Path

BRANCH = "codex/flagtree-unified-fixes"
BASE = "6efe5a03e5053fa273c181ad2b961d042175936d"
INTEGRATION = "bbc6025ac"
RELEASE = "f3a4777f7d153efd999d2d4ee950561175a9d25a"
OUT = Path("work/2026-12-19/pr32-f06-749/unified")
COMPILER = Path("work/2026-12-18/pr32-f06-749/compiler19")
ISSUES = Path("reports/issue-fixes/index.json")
REPLAY = OUT.parent / "compiler/replay.csv"
GROUPS = Path("work/2026-12-18/pr1643-xbenchmark/scope-749/prs.csv")
PATCHES = Path("reports/issue-fixes/submission-20261216-kl3-precision-310295e32")
# The old F24 aggregate includes regression-only cases and patches outside
# PR 1643. Keep the historical association, but only count the code in the PR.
F24_SCOPE = {"F24","M170","U43"}
BUILDS = ["build3", "build4", "build5", "build7", "build8", "build9", "build10-r1", "build11-r1", "build12-r1", "build13",
          "build14-m58-r1"]
DIAG = "review-local/f06-all-models-20261119/results/pr32-f06-749-20261219/diagnosis/priority10"
RETEST = Path(DIAG).parents[1].with_name("pr32-f06-749-20261219-build5-v25")
OPS = RETEST.with_name("pr32-f06-749-20261219-build5-queue") / "diagnosis/delegated-tuning/paired/operators"
# Explicit mappings for commits without an Issue trailer (including the KL3 tile estimator).
EARLY = {"7aa2fb2be": ["M204", "M205"], "f3a4777f7": ["M204"], "8e5c773fe": ["M217", "M251"], "e876f171e": ["M217", "M251"]}
REVIEW = {"M01": "F06 动态 Linear 覆盖不足", "M160": "F06 可选候选未部署，模型 FP16 溢出",
          "M195": "F06 版本未覆盖", "M200": "任务入口覆盖不完整", "M208": "F06 候选上下文缺失"}


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_text())


def resolve(ref):
    return git("rev-parse", "--verify", ref+"^{commit}")


def csv_text(entries):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=list(entries[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(entries)
    return text.getvalue()


def publish(name, text, check):
    file = OUT / name
    if check:
        if not file.is_file() or file.read_bytes() != text.encode():
            raise ValueError(f"Stale unified branch ledger: {file}")
    else:
        tmp = file.with_name(f".{name}-{os.getpid()}.tmp")
        tmp.write_text(text)
        tmp.replace(file)


def verify_patches(builds, pr_commit):
    """Reconstruct both inputs in an isolated object store. Never touch a worktree index."""
    objects = git("rev-parse", "--path-format=absolute", "--git-path", "objects")
    with tempfile.TemporaryDirectory(prefix="flagtree-ledger-") as scratch:
        git("init", "--quiet", "--bare", scratch)
        env = dict(os.environ, GIT_ALTERNATE_OBJECT_DIRECTORIES=objects,
                   GIT_INDEX_FILE=os.path.join(scratch, "replay.index"))
        def replay(*args):
            return subprocess.check_output(["git", "--git-dir", scratch, *args], env=env, text=True).strip()
        for tree, meta in builds.items():
            d = COMPILER / meta["build"]
            for start, patch in ((BASE, "combined.patch"), (pr_commit, "native.patch")):
                replay("read-tree", start)
                replay("apply", "--cached", "--whitespace=nowarn", str((d / patch).resolve()))
                if replay("write-tree") != tree:
                    raise ValueError(f"Patch does not reconstruct the compiler source: {d / patch}")


def attach_notes():
    """Keep a per-commit lookup in Git without adding the project ledger to the compiler."""
    ref = "flagtree-fixes"
    state = read(OUT/"branch.json")
    builds = {b["commit"]:b for b in state["builds"]}
    notes = {state["pr_commit"]:{"prs":[
        {k:r[k] for k in ("pr","issues","pr_head","replay_tree","url")}
        for r in csv.DictReader((OUT/"pull_requests.csv").open())]}}
    for row in csv.DictReader((OUT/"native.csv").open()):
        notes[row["commit"]] = {"issues":row["issues"].split("|"),"files":row["files"].split("|")}
    existing = {s.split()[1] for s in git("notes","--ref="+ref,"list").splitlines()}
    for commit, contents in notes.items():
        contents.update(branch=BRANCH,commit=commit,tree=git("rev-parse",commit+"^{tree}"),
                        index="reports/FlagTree问题修复索引.md", ledger=str(OUT/"issues.csv"))
        if commit in builds:
            contents["build"] = builds[commit]
        if commit in existing:
            if json.loads(git("notes","--ref="+ref,"show",commit)) != contents:
                raise ValueError(f"Existing note differs; retained without changes: {commit}")
            continue
        subprocess.run(["git","-c","user.name=Codex","-c","user.email=codex@localhost",
                        "notes","--ref="+ref,"add","-F","-",commit], check=True, text=True,
                       input=json.dumps(contents,ensure_ascii=False,indent=2)+"\n")
        assert json.loads(git("notes","--ref="+ref,"show",commit)) == contents


def verified_build5(builds):
    """Track the six independent qualification runs without mixing them into the previous failures."""
    path = RETEST/"entry-check.csv"
    if not path.is_file():
        return None
    base = read(RETEST/"baseline.json")
    build = builds[base["integration"]]
    assert build["build"] == "build5" and base["lib"] == build["lib"] and base["f06"].endswith(".v25")
    rows = list(csv.DictReader(path.open()))
    if len(rows) != 6:
        return None
    assert {(x["index"],x["dtype"]) for x in rows} == {(i,t) for i in ("1","12","33") for t in ("float32","float16")}
    for row in rows:
        d = RETEST/row["receipt"]
        assert sha(d/"receipts.tgz") == row["archive"] == read(d/"verified.json")["archive"]
        rt,run = read(d/"raw/runtime.json"),read(d/"raw/execution.json")
        assert run["integration"] == build["tree"] and rt["lib"] == build["lib"]
        assert rt["compiler_backend"] == build["compiler"] and rt["wheel"] == base["f06_wheel"]
        assert run["phase"] == "done" and run["covered_batches"] == run["task_calls"] == 320
        assert run["score"]["score"] == run["a100"] and read(d/"release.json")["closed"]
    return f"SDNN 并发 64/64。v25 实卡 [BGE、MiniLM、Jina 六项](../../../../{RETEST}/entry-check.md) 各 320/320 批，得分与 A100 一致"


def verified_build7(builds):
    v = read(OPS/"masks49/result.json")
    d = Path(v["receipt"])
    run = read(d/"raw/execution.json")
    b = builds[run["tree"]]
    assert b["build"] == "build7" and run["lib"] == b["lib"] and v["commit"] == b["commit"]
    assert sha(d/"receipts.tgz") == v["archive"] == read(d/"verified.json")["archive"]
    assert v["rc"] == 0 and read(d/"release.json")["closed"]
    assert all(read(d/(k+".json"))["health.json"]["state"] == "passed"
               for k in ("native-health", "native-health-after"))
    assert len(run["rows"]) == len({r["name"] for r in run["rows"]}) == 2460
    assert all(r["guarded"] and r["launches"] == 1 and r["mismatches"] == 0 for r in run["rows"])
    assert run["extra"] == [63,64,65,127,128,129,195,257,513]
    label = f"[位置扫描 2460/2460 和 9 种宽度保护区](../../../../{OPS}/masks49/result.json)，编译器树 {b['tree'][:12]}"
    for precision in ("32", "16"):
        path = OPS/f"jina{precision}"/"verified-run.json"
        if not path.is_file():
            continue
        check = read(path)
        if not check.get("verified") or not check.get("score_pass"):
            continue
        assert check["lib"] == b["lib"] and check["tree"] == b["tree"]
        assert check["dtype"] == "float"+precision and check["items"] == 78700
        folder = Path(check["receipt"])
        assert sha(folder/"receipts.tgz") == check["archive"] == read(folder/"verified.json")["archive"]
        assert read(folder/"release.json")["closed"] and check["native_pre"] and check["native_post"]
        actual = read(folder/"raw/execution.json")
        assert actual["phase"] == "done" and actual["task_calls"] == actual["covered_batches"] == 2460
        assert read(folder/"raw/eval.json")["main_score"] == check["score"]
        assert abs(check["score"]/check["a100"]-1) < 0.05
        label += f" · [m049 新调度 FP{precision} 得分 {check['score']:.5f}](../../../../{path})"
    return label


def verified_build8(builds):
    path = OPS/"auto/joint/reunion/speed/codegen/dispatch/m231"
    data = read(path/"summary.json")
    build = builds[data["compiler"]]
    assert build["build"] == "build8" and data["lib"] == build["lib"]
    assert data["commit"] == build["commit"] and data["device_runs"] == 0
    kernels = read(path/"kernels.json")
    changed = {key for key, row in kernels.items()
               if row["versions"]["build7"]["sha"] != row["versions"]["build8"]["sha"]}
    assert len(kernels) == data["kernels"] and changed == set(data["changed"])
    for name in changed:
        versions = kernels[name]["versions"]
        assert versions["build8"]["lib"] == build["lib"]
        assert versions["history"]["sha"] == versions["build8"]["sha"]
        assert versions["history"]["llvm_body"] == versions["build8"]["llvm_body"]
    assert data["tests8"] == {"passed": 14} and data["unchanged"] == 133
    run = verified_m231_run(builds, path, 0, "build8")
    assert run["passed"] == 731 and len(run["rows"]) == 738
    assert len([r for r in run["rows"] if not r["ok"] and r["key"].startswith("scan-i64-")]) == 7
    return (f"[M231 离线核对 {len(kernels)} 组，{len(changed)} 组恢复历史机器码]"
            f"(../../../../{path}/README.md) · [P800 原核 12/12，宽扫描另有 7 项失败](../../../../{path}/p800/README.md)")


def verified_m231_run(builds, path, i, name):
    entry = read(path/"p800/verified.json")["runs"][i]
    b = builds[entry["tree"]]
    folder = Path(entry["receipt"])
    assert b["build"] == name and b["commit"] == entry["commit"]
    assert sha(folder/"receipts.tgz") == entry["archive"] == read(folder/"archive.json")["sha"]
    assert read(folder/"release.json")["closed"] and read(folder/"raw/remote-release.json")["closed"]
    for tag in ("native-health", "native-health-after"):
        gate = read(folder/"raw"/(tag+".json"))
        assert gate["rc"] == 0 and gate["health.json"]["state"] == "passed"
    run = read(folder/"raw/execution.json")
    assert run["tree"] == b["tree"] and run["lib"] == b["lib"] == entry["lib"]
    if i in (0, 1):
        assert len(run["rows"]) == run["actual_launches"] == entry["tests"]
        assert all(r["launch"]["count"] == 1 and not r["launch"]["errors"] for r in run["rows"])
        detail = read(path/"kernels.json")
        for key in read(path/"summary.json")["changed"]:
            image = folder/"raw/evidence"/(key+".xpubin")
            assert sha(image) == run["images"][key]["sha"] == detail[key]["versions"]["history"]["sha"]
            assert sum(r["ok"] for r in run["rows"] if r["key"] == key) == 3
    return run


def verified_build9(builds):
    path = OPS/"auto/joint/reunion/speed/codegen/dispatch/m231"
    run = verified_m231_run(builds, path, 1, "build9")
    assert run["phase"] == "done" and run["passed"] == len(run["rows"]) == 830
    assert all(r["ok"] and all(c["guards"] and not c["bad"] for c in r["checks"]) for r in run["rows"])
    assert sum(r["key"].startswith("scan-i64-") for r in run["rows"]) == 128
    unit = verified_m231_run(builds, path, 2, "build9")
    assert unit["rc"] == 0 and len(unit["tests"]) == 78 and set(unit["tests"].values()) == {"passed"}
    assert len(unit["launches"]) == 246 and all(a["count"] == 1 and not a["errors"] for a in unit["launches"])
    return f"[P800 原核与保护区 830/830，含宽扫描 128/128，独立 JIT 测试 78/78](../../../../{path}/p800/README.md)"


def verified_m58(builds):
    """Separate the compiler-only export from the actual batch4.7 P800 build."""
    root = Path("review-local/f06-all-models-20261119/results/pr32-f06-749-20261225-m58")
    result = read(root/"builds.json")
    export = result["compiler"]
    build = builds[export["compiler"]]
    assert build["build"] == "build14-m58-r1" and build["commit"] == export["commit"]
    d = COMPILER / build["build"]
    assert sha(d/"m58-row.patch") == result["patch"] and result["lib"] == build["lib"]
    assert read(d/"origin.json") == export
    assert git("diff", "--name-only", export["commit"]+"^", export["commit"]).splitlines() == export["paths"]
    replay = read(Path("work/2026-12-25/f06-cold-graphs/m58-compiler")/build["build"]/"replay.json")
    assert replay["lib"] == build["lib"] and len(replay["records"]) == 3
    for row in replay["records"]:
        for direction in ("lm2gm", "gm2lm"):
            def size(sizes):
                return sum(int(k)*v for k, v in sizes.items())
            assert size(row["original"][direction]) == size(row["after"][direction])
        assert sum(row["original"]["lm2gm"].values()) == 16*sum(row["after"]["lm2gm"].values())
    return f"[M58 行掩码读写，统一分支离线回放三核。P800 单列 batch4.7 对照](../../../../{root}/README.md)"


def verified_build13(builds):
    root = OPS/"auto/joint/reunion/build13"
    checks = read(root/"row/offline.json")
    build = builds[checks["compiler"]]
    assert build["build"] == "build13" and build["commit"] == read(root/"row/commits.json")["compiler"]
    assert checks["lib"] == build["lib"] and checks["stage"] == build["stage"]
    assert checks["pytest"]["ir"] == 40 and checks["isa"] == sha(root/"row-isa.csv")
    assert checks["patch"] == sha(COMPILER/"build13/m231-row.patch")
    cases = checks["controls"]
    assert len(cases) == 212 and all(c["old"] == c["sha"] for c in cases if c["group"] in ("guards1","pool"))
    assert read(root/"arithmetic.json")["failed"] == 0
    kernels = read(root/"records-D.json")
    assert len(kernels) == 40 and sum(not c["match"] for c in kernels.values()) == 6
    label = "行偏移读取，离线编译 40/40，设备待验证"
    if (root/"row/verified.json").is_file():
        data = read(root/"row/verified.json")["native"]
        run = Path(data["raw"])
        x = read(run/"execution.json")
        assert data["execution"] == sha(run/"execution.json") and build["lib"] == x["lib"] and build["tree"] == x["tree"]
        assert x["phase"] == "done" and x["passed"] == 124 and len(x["unit"]) == 102
        assert len(x["rows"]) == 22 and all(c["ok"] for c in x["rows"])
        assert read(run/"remote-release.json")["closed"] and read(run.parent/"release.json")["closed"]
        assert all(read(run/(n+".json"))["health.json"]["state"] == "passed" for n in ("native-health", "native-health-after"))
        label = "行偏移读取，P800 实卡 124/124"
    return f"[M231 {label}](../../../../{root}/README.md)"


def verified_build12(builds):
    root = OPS/"auto/joint/reunion/build12"
    proof = read(root/"proof.json")
    checks = read(root/"offline.json")
    run = proof["rows"]["unified"]
    image = proof["source_image"]
    build = builds[run["tree"]]
    assert build["build"] == "build12-r1" and build["commit"] == read(root/"commits.json")["compiler"]
    assert build["lib"] == checks["lib"] == image["lib"] == run["lib"]
    assert build["tree"] == image["tree"] == checks["compiler"]
    assert build["stage"] == checks["stage"] and sha(root/"offline.json") == proof["offline"]
    assert checks["pytest"]["ir"] == 32 and len(checks["controls"]) == 212
    assert image["files"] == 1409 and sha(root/"periodic.json") == checks["isa"]
    assert read(root/"site12-1.json")["remote"]["manifest"] == image["manifest"]
    assert proof["pr"] == sha(root/"pr2010/comparison.json")
    revision = read(root/"pr2010/revision/revision.json")
    assert revision["evidence"] == sha(root/"proof.json")
    for arm, total in (("unified",92),("parent",1),("head",1),("full",289)):
        row = proof["rows"][arm]
        path = Path(row["source"])
        assert sha(path/"execution.json") == row["receipt"]
        actual = read(path/"execution.json")
        assert actual["lib"] == row["lib"] and actual["tree"] == row["tree"]
        assert actual["passed"] == row["passed"] == total and actual["phase"] == "done"
        assert all(t["ok"] and all(c["guards"] and not c["bad"] for c in t["checks"]) for t in actual["rows"])
        assert read(path/"remote-release.json")["closed"]
        assert {t["stage"] for t in row["arm_health"]} == {"native-health","native-health-after"}
        for health in row["arm_health"]:
            fp = Path(health["path"])
            assert sha(fp) == health["sha"] and read(fp)["health.json"]["state"] == "passed"
    assert revision["tree"] == proof["rows"]["full"]["tree"] and revision["reverse_verified"]
    for limit in (2048,1024):
        name = f"bias_{limit}"
        assert run["jit"][name]["sha"] == proof["rows"]["full"]["jit"][name]["sha"]
    return (f"[M231 周期读取，统一版 P800 92/92，#2010 独立修订 289/289]"
            f"(../../../../{root}/README.md)")


def offline_build11(builds):
    root = OPS/"auto/joint/reunion/build11"
    proof = read(root/"offline.json")
    build = builds[proof["compiler"]]
    assert build["build"] == "build11-r1" and build["lib"] == proof["lib"]
    assert build["commit"] == read(root/"commits.json")["compiler"]
    assert proof["stage"] == build["stage"] and proof["isa"] == sha(root/"isa.json")
    assert proof["host_sha"] == sha(Path(proof["host"]))
    assert proof["pytest"]["ir"] == 22 and len(proof["controls"]) == 204
    kernels = list(read(root/"isa.json")["code"].values())
    assert len(kernels) == 8 and all(not k["unverified"] for k in kernels)
    changed = [k for k in kernels if k["meta"]["sha"] != k["prior"]["sha"]]
    assert len(changed) == 4 and all(k["reads"] == {"2":64, "dynamic":1}
                                      and k["prior"]["reads"] == {"2":64, "8":64} for k in changed)
    path = root/"reservation-1798030718242697277/report"
    actual = read(path/"proof.json")
    assert actual["native"]["passed"] == 66 and len(actual["results"]) == 6 and not actual["pending"]
    assert all(x["score_pass"] for x in actual["results"].values())
    return f"[M231 设备回归 66/66，六项整模任务分通过，公开输出另列](../../../../{path}/README.md)"


def verified_build10(builds):
    root = OPS/"auto/joint/reunion/build9"
    audit = read(root/"diagnostics/verification.json")
    run = root/audit["folder"]
    raw = run/"raw"
    build = builds[audit["stage"]]
    assert build["build"] == "build10-r1" and build["lib"] == audit["lib"]
    assert build["commit"] == read(COMPILER/"build10-r1/origin.json")["commit"]
    assert audit["guarded"] and audit["health"]["released"]
    assert sha(run/"receipts.tgz") == audit["health"]["archive"] == read(run/"archive.json")["sha"]
    assert read(run/"release.json")["closed"] and read(raw/"remote-release.json")["closed"]
    for tag in ("native-health", "native-health-after"):
        health = read(raw/(tag+".json"))
        assert health["rc"] == 0 and health["health.json"]["state"] == "passed"
    assert read(raw/"completion.json")["rc"] == 0
    ex = read(raw/"execution.json")
    assert ex["phase"] == "done" and ex["lib"] == build["lib"] and ex["tree"] == build["tree"]
    assert not ex["uses_embedding"] and ex["images"] == audit["images"]
    assert len(ex["trials"]) == ex["actual_launches"] == audit["launches"] == 324
    assert ex["unit"] == audit["unit"] and len(ex["unit"]) == 96
    assert {tuple(v) for v in ex["unit"]} == {
        (block,n) for block in (16,32,64,128,256,512)
        for n in (15,16,17,31,32,33,63,64,65,127,128,129,195,257,270,513)}
    assert all(t["input"]["guards"] and not t["input"]["bad"] and t["positions"]["guards"] and not t["untouched"]
               and t["launch"]["count"] == 1 and not t["launch"]["errors"] for t in ex["trials"])
    new = [t for t in ex["trials"] if t["image"].startswith("new")]
    old = [t for t in ex["trials"] if t["image"] == "old32"]
    assert len(new) == 260 and all(not t["out_of_bounds"] and not t["positions"]["bad"] for t in new)
    assert len(old) == 64 and all(t["out_of_bounds"] for t in old)
    for kind in ("data", "ordered"):
        def series(rows):
            return [(t["input"]["observed"], t["positions"]["expected"]) for t in rows if t["kind"] == kind]
        assert series(new) == series(old) and len(series(new)) == 32
    model = read(root/"audit.json")["results"]["m007-16"]
    proof = read(root/"diagnostics/position-full.json")
    assert model["compiler"] == audit["stage"] and model["lib"] == build["lib"]
    assert model["commit"] == build["commit"] and proof["receipt"] == model["folder"]
    full = root/model["folder"]
    assert model["health"]["released"] and sha(full/"receipts.tgz") == model["health"]["archive"]
    assert read(full/"release.json")["closed"] and read(full/"raw/remote-release.json")["closed"]
    for name in ("native-health", "native-health-after"):
        assert read(full/"raw"/(name+".json"))["health.json"]["state"] == "passed"
    assert read(full/"raw/completion.json")["rc"] == 0
    assert read(full/"raw/runtime.json")["lib"] == build["lib"]
    trace = read(full/"raw/coverage.json")
    rows = read(full/"raw/length-result.json")["rows"]
    assert sha(full/"raw/coverage.json") == proof["coverage_sha"]
    assert len(rows) == len(trace["batches"]) == 320 and sum(r["count"] for r in rows) == 5093
    assert rows[316] == proof["pair"] and trace["batches"][316] == proof["coverage"]
    assert rows[316]["shape"] == [16,270] and rows[316]["digest"] == proof["input_sha"]
    assert all(a["digest"] == b["digest"] and a["route"] == b["route"]
               for a,b in zip(rows,trace["batches"],strict=True))
    ex = read(full/"raw/execution.json")
    assert ex["phase"] == "done" and ex["covered_batches"] == trace["covered"] == 297
    assert ex["score"] == ex["a100"] == model["score"] == model["a100"] == 0.63447
    assert model["output_pass"] == model["output_count"] == 1
    return f"[P800 位置索引 260/260，短行原核对照 0/64，JIT 96/96，MPNet FP16 完整 320 批，得分 0.63447](../../../../{root}/README.md)"


def component_for(files):
    runtime = [p.startswith("scripts/kl3_f06/") for p in files]
    if any(runtime):
        return "F06 与运行器" if all(runtime) else "混合变更待核对"
    return "FlagTree"


def sync(index, check=False):
    assert LocalPath.cwd() == ROOT
    head, pr_head = resolve("refs/heads/"+BRANCH), resolve(INTEGRATION)
    records = {item["id"]:item for item in index["items"]}
    assert len(records) == index["count"]
    replay = list(csv.DictReader(REPLAY.open()))
    assert len(replay) == len({r["pr"] for r in replay}) == 32
    assert git("rev-parse", pr_head+"^") == BASE
    assert replay[0]["before"] == BASE
    assert all(a["result_tree"] == b["before"] for a,b in zip(replay,replay[1:]))
    assert replay[-1]["result_tree"] == git("rev-parse", pr_head+"^{tree}")
    ids = collections.defaultdict(set)
    for row in csv.DictReader(GROUPS.read_text(encoding="utf-8-sig").splitlines()):
        if row["原29组"] in records:
            ids[row["PR"]].add(row["原29组"])
    # Explicit PR associations in maintained notes. A mention of a control PR
    # or a file shared with an operator is not sufficient evidence.
    for key, item in records.items():
        for note in item.get("notes", []):
            for number in re.findall(r"PR #(\d+)（",note):
                ids[number].add(key)
    ids["1643"].add("F24")
    ids["2044"].add("M124")
    ids["2046"].add("D03")
    catalog = list(csv.DictReader((PATCHES/"pr-patches.csv").read_text(encoding="utf-8-sig").splitlines()))
    grouped = collections.defaultdict(list)
    for group in catalog:
        root = group["组"]
        if root == "loops":
            root = "M31"
        numbers = [k for k in ids if root in ids[k]]
        for n in numbers:
            for issue in group["覆盖编号"].split():
                if issue not in records:
                    continue
                grouped[issue].append(n)
                if n != "1643" or issue in F24_SCOPE:
                    ids[n].add(issue)
    assert {"M128","M198"} <= ids["2010"] and {"M174","M194"} <= ids["1995"]
    by_key = collections.defaultdict(list)
    pr_rows = []
    for row in replay:
        number = row["pr"]
        keys = sorted(ids[number])
        assert keys and all(k in records for k in keys),number
        pr_rows.append(dict(pr=number,issues="|".join(keys),title=row["title"],url=row["url"],
                            pr_head=row["head"],replay_tree=row["result_tree"],integration=pr_head,
                            files=row["files"],paths=row["paths"]))
        for key in keys:
            by_key[key].append("#"+number)
    fixes = collections.defaultdict(list)
    runtime_fixes = collections.defaultdict(list)
    native = []
    builds = {}
    for name in BUILDS:
        d = COMPILER/name
        meta = read(d/"compiled.json")
        stage = read(d/"stage.json")
        assert meta["base"] == BASE
        assert meta["lib"] == stage["_C/libtriton.so"] == sha(d/"build/libtriton.so")
        assert meta["compiler"] == stage["backends/xpu/compiler.py"] == sha(d/"site/triton/backends/xpu/compiler.py")
        if check:
            for file, digest in stage.items():
                if sha(d/"site/triton"/file) != digest:
                    raise ValueError(f"Staged file differs from manifest: {name}/{file}")
            backend = subprocess.check_output(["git", "show", meta["tree"]+":third_party/xpu/backend/compiler.py"])
            assert hashlib.sha256(backend).hexdigest() == meta["compiler"]
        builds[meta["tree"]] = dict(build=name, tree=meta["tree"], lib=meta["lib"], compiler=meta["compiler"],
                                    stage=sha(d/"stage.json"), staged_files=len(stage),
                                    combined_patch=sha(d/"combined.patch"),native_patch=sha(d/"native.patch"))
        # Later unified commits also contain runner code. Match an explicit
        # compiler-only export only after comparing every other tracked file.
        if (d/"origin.json").is_file():
            origin = read(d/"origin.json")
            commit = origin["commit"]
            assert git("rev-parse",commit+"^{tree}") == origin["checkout"]
            assert meta["tree"] == origin["compiler"]
            delta = git("diff","--name-only",commit,meta["tree"]).splitlines()
            assert delta == origin["excluded"] and all(x.startswith("scripts/kl3_f06/") for x in delta)
            assert not git("diff","--name-only",commit,meta["tree"],"--",".",":(exclude)scripts/kl3_f06")
            builds[meta["tree"]].update(source_commit=commit,checkout=origin["checkout"],origin=sha(d/"origin.json"))
    git("merge-base","--is-ancestor", RELEASE, head)
    pending = []
    for commit in git("rev-list","--reverse","--first-parent",pr_head+".."+head).splitlines():
        message = git("log","-1","--format=%B", commit)
        keys = EARLY.get(commit[:9],[])
        for group in re.findall(r"^Issues?:\s*(.+)$",message,re.M):
            keys = keys + re.findall(r"\b[A-Z]+\d+[a-z]?\b", group)
        files = git("diff","--name-only",commit+"^",commit).splitlines()
        component = component_for(files)
        if not keys or set(keys)-set(records) or component == "混合变更待核对":
            pending.append(commit[:12])
        if component != "混合变更待核对":
            ledger = runtime_fixes if component == "F06 与运行器" else fixes
            for key in dict.fromkeys(keys):
                ledger[key].append(commit)
        tree = git("rev-parse",commit+"^{tree}")
        match = [v for t,v in builds.items() if t == tree or v.get("source_commit") == commit]
        assert len(match) <= 1
        if match:
            assert component == "FlagTree"
            match[0]["commit"] = commit
        native.append(dict(commit=commit,tree=tree,issues="|".join(keys),component=component,title=message.splitlines()[0],
                           files="|".join(files),build=match[0]["build"] if match else ""))
    assert all("commit" in x for x in builds.values())
    if check and pending:
        raise ValueError(f"Unregistered issues: {pending}")
    if check:
        checkout = str(OUT/"FlagTree")
        if git("-C",checkout,"branch","--show-current") != BRANCH or git("-C",checkout,"rev-parse","HEAD") != head:
            raise ValueError("The designated worktree is not at the unified branch head")
        if git("-C",checkout,"status","--porcelain"):
            raise ValueError("Uncommitted files in the unified worktree")
        verify_patches(builds,pr_head)
    external = {r["id"]:r for r in csv.DictReader((OUT/"runtime/issues.csv").open())}
    table = []
    for key, item in records.items():
        commits = ([pr_head] if key in by_key else [])+fixes.get(key,[])
        status = ("32 PR 重放" if key in by_key else "分支增量" if key in fixes else
                  "仅历史组合关联，未计入合入数" if key in grouped else
                  "外部组件" if key in REVIEW or key in runtime_fixes else "没有本批单项合入证据")
        table.append(dict(id=key,title=item["title"],group=item["group"],flag_tree=status,
                          pr="|".join(by_key.get(key,[])),commits="|".join(commits),
                          runtime_commits="|".join(runtime_fixes.get(key,[])),
                          historical_group="|".join(grouped.get(key,[])),
                          external=REVIEW.get(key,external.get(key,{}).get("runtime_review","")),
                          issue_status=item["status"],related="|".join(item.get("related", [])),
                          paths="|".join(item.get("fix_paths", []))))
    total = len(set(by_key)|set(fixes))
    state = dict(branch=BRANCH,main=BASE,head=head,tree=git("rev-parse",head+"^{tree}"),pr_commit=pr_head,
                 pinned_release=RELEASE,issues=len(table),mapped=total,pr_count=len(pr_rows),pr_issues=len(by_key),
                 native_issues=len(fixes),runtime_issues=len(runtime_fixes),pending=pending,builds=list(builds.values()),replay=sha(REPLAY))
    publish("issues.csv",csv_text(table),check)
    publish("pull_requests.csv",csv_text(pr_rows),check)
    publish("native.csv",csv_text(native),check)
    publish("branch.json",json.dumps(state,ensure_ascii=False,indent=2)+"\n",check)
    doc = f"""# FlagTree 统一修复分支

本地分支 **{BRANCH}** 的当前提交是 {head}，源码树为 {state['tree']}。[源码工作树](FlagTree/) · [问题索引](../../../../reports/FlagTree问题修复索引.md) · [全部问题对照](issues.csv) · [32 份 PR](pull_requests.csv) · [逐提交增量](native.csv) · [构建指纹](branch.json)

~~~mermaid
flowchart LR
 M["官方 main<br/>6efe5a03e505"] --> P["32 PR<br/>bbc6025ac"]
 P --> A["M204、M205<br/>build3"]
 A --> B["M209 独立掩码写回<br/>build4"]
 B --> C["M210 SDNN 并发转换<br/>build5"]
 C --> D["M212 行扫描同步<br/>build7"]
 D --> E["M231 前缀掩码读取<br/>build8"]
 E --> F["M212 多列扫描同步<br/>build9"]
 F --> G["M212、M230 短行分组扫描<br/>build10-r1"]
 G --> H["M231 多行连续掩码读取<br/>build11-r1，实卡 66/66"]
 H -. 配套复测 .-> S["F06 归约候选与计时复核<br/>六项任务得分达标"]
 H --> I["M231 跨周期读取<br/>build12-r1，实卡 92/92"]
 I --> J["M231 带行偏移的分段读取<br/>build13"]
 J --> K["M58 整行掩码连续读写<br/>build14-m58-r1"]
 A -. 原批次搭配 .-> R["F06 v19 与任务运行器"]
~~~

总表保留 {len(table)} 条历史记录。编译器源码可追踪到 {total} 个编号，其中 {len(by_key)} 个关联 32 份 PR，{len(fixes)} 个有本地原生增量。仅改动 scripts/kl3_f06 的提交另列在 runtime_commits，涉及 {len(runtime_fixes)} 个编号。部署状态以各次运行的源码哈希、wheel 和回执为准。待核对的增量提交有 {len(pending)} 个。

| 版本 | 编译提交 | libtriton.so | XPU compiler.py | 验证范围 | 补丁起点 |
|---|---|---|---|---|---|
"""
    labels = {"build3":"四机原回执，10 项整模复核", "build4":"P800 融合核及独立掩码回归，整模见复测报告",
              "build5":verified_build5(builds) or "编译器离线并发重放",
              "build7":verified_build7(builds),
              "build8":verified_build8(builds),
              "build9":verified_build9(builds),
              "build10-r1":verified_build10(builds),
              "build11-r1":offline_build11(builds),
              "build12-r1":verified_build12(builds),
              "build13":verified_build13(builds),
              "build14-m58-r1":verified_m58(builds)}
    proof = Path(DIAG)/"attribution.json"
    if proof.is_file():
        pair = read(proof).get("paired",{})
        if pair.get("passed") and builds[pair["tree"]]["build"] == "build4":
            labels["build4"] = f"P800 掩码回归及 m010 FP16 整模通过，{pair['covered']}/{pair['batches']} 批，得分 {pair['task']['score']}"
    for item in builds.values():
        path = f"../../../../{COMPILER}/{item['build']}"
        links = f"[main]({path}/combined.patch) · [32 PR]({path}/native.patch)"
        doc += f"| {item['build']} | {item['commit'][:12]} | {item['lib'][:12]} | {item['compiler'][:12]} | {labels.get(item['build'],'待登记验证范围')} | {links} |\n"
    doc += f"""
[原 10 项诊断与回执](../../../../{DIAG}/coverage.md) · [运行器、F06 与厂商组件](runtime/README.md) · [原始 PR 重放顺序](../compiler/replay.csv)

[M212、M213 实卡验收与 m010 逐算子对照](../../../../{OPS}/README.md) · [新候选与重放说明](FlagTree/scripts/kl3_f06/cost_aware/README.md)

[build5 与 F06 v25 复测](../../../../{RETEST}/restart.md) · [原失败 10 项单独统计](../../../../{RETEST}/diagnosis/priority10/README.md) · [57 项限制核查的历史版本](../../../../{RETEST}/diagnosis/priority10/limits57.md)

本地 [#2010 修订及独立回归](../../../../{OPS}/auto/joint/reunion/build12/pr2010/revision/README.md)关联 Issue #2000，性能回归登记在 M231。原 32 份 PR 的重放记录保留线上版本指纹。[运行时镜像与同卡结果](../../../../{OPS}/auto/joint/reunion/build12/README.md) · [历史候选策略](../../../../{OPS}/auto/joint/reunion/build12/candidates.md)

按[覆盖编号](../../../../{PATCHES}/pr-patches.csv)和[依赖关系](../../../../{PATCHES}/dependency-refs.csv)展开聚合项。例如 #2010 同时覆盖 M128 的搬运部分和 M198 的缓存复用，#1995 同时包含 M174 和 M194。原 F24 组合中的其他独立补丁与回归不计入 #1643 的源码合入数。映射只说明相关改动存在，未认证整个编号的所有路径。

### 更新和校验

在主项目根目录执行命令。新的原生修复在独立工作树提交，提交说明末行用 Git trailer 格式记录实际编号，例如 `Issue: M209`。新增构建写入生成器的 BUILDS 清单。同步上游时保留现有提交祖先关系，重新构建，按新树记录回执。运行器与独立 wheel 沿用各自清单。一个文件被修改过不足以证明某个问题已修复。

~~~sh
git -C {OUT}/FlagTree status --short --branch
python reports/issue-fixes/build_index.py
python3 reports/issue-fixes/unified_branch.py --check
git log --notes=flagtree-fixes --notes=flagtree-runtime {BASE[:12]}..{BRANCH}
~~~

需要把新提交的编号和构建指纹存入本地 Git 时，运行 `python3 reports/issue-fixes/unified_branch.py --check --notes`。该命令只补充缺失的注释，保留已有内容。历史注释反映登记时的版本，当前状态以问题表和回执为准。Git 注释不会改变编译器源码树。

校验核对 PR 顺序、分支祖先、增量问题号、源码树、构建库、Python 后端及独立工作树。逐个核对 stage.json 中列出的文件。在临时 Git 仓库从 main 重放完整补丁，从 32 PR 提交重放原生增量，两条路径均须还原该版本源码树。旧回执保留实测版本。源码提交、构建完成、设备验收分别记录。
"""
    publish("README.md",doc,check)
    return {k:state[k] for k in ("branch","main","head","tree","issues","mapped","pending")}


if __name__=="__main__":
    arg=argparse.ArgumentParser()
    arg.add_argument("--check",action="store_true")
    arg.add_argument("--notes",action="store_true")
    args=arg.parse_args()
    if args.notes and not args.check:
        arg.error("--notes requires --check")
    print(json.dumps(sync(read(ISSUES),args.check),indent=2))
    if args.notes:
        attach_notes()
