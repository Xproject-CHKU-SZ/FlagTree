"""F08 shared-memory checks. Run from a FlagTree checkout, no device launch."""
import argparse
import ast
import collections
import csv
import datetime
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CASES = ("disjoint", "overlap", "alias")
ARMS = ("generic", "xpu")
XPU = "third_party/xpu/"
SOURCES = {
    "lib/Analysis/CMakeLists.txt": ("Allocation.cpp", "Alias.cpp"),
    "lib/Analysis/Allocation.cpp": ("resolveAliasBufferLiveness", "buildInterferenceGraph"),
    "lib/Analysis/Alias.cpp": ("SharedMemoryAliasAnalysis", "LocalAllocOp"),
    "lib/Conversion/TritonGPUToLLVM/AllocateSharedMemoryUtility.cpp":
        ('"allocation.offset"', '"ttg.shared"'),
    XPU + "lib/CMakeLists.txt": ("add_subdirectory(Analysis/NewAnalysis)",),
    XPU + "lib/Conversion/TritonXPUToLLVM/AllocateXPUSharedMemory.cpp":
        ("getXPUAllocationAnalysisScratchSize", "attachAllocationSizeAndOffsetAttr"),
    XPU + "triton_xpu.cc": ('"add_allocate_xpu_shared_memory"',),
    XPU + "lib/Dialect/TritonXPU/Transforms/MemoryInplace.cpp": ("lmInplace", "AllocaOp"),
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def source_audit(db=None):
    # Static routing hints only. A name in source never proves execution.
    files = {}
    for name, tokens in SOURCES.items():
        path = ROOT / name
        body = path.read_text() if path.is_file() else ""
        files[name] = {"sha256": digest(path) if path.is_file() else None,
                       "missing": [t for t in tokens if t not in body]}
    compiler = ROOT / XPU / "backend/compiler.py"
    calls = {}
    if compiler.is_file():
        for item in ast.walk(ast.parse(compiler.read_text())):
            if isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute):
                calls[item.func.attr] = item.lineno
    expected = ("add_tritonxpu_alloca_pass", "add_tritonxpu_memory_inplace_pass",
                "add_allocate_xpu_shared_memory", "add_tritonsdnn_multi_buffer_pass")
    files[str(compiler.relative_to(ROOT))] = {
        "sha256": digest(compiler) if compiler.is_file() else None,
        "lines": {k: calls.get(k) for k in expected}, "missing": sorted(set(expected)-calls.keys())}
    result = {"files": files, "translation_units": None}
    if db:
        entries = json.loads(db.read_text())
        paths = {(Path(e["directory"]) / e["file"]).resolve() for e in entries}
        result["compile_commands_sha256"] = digest(db)
        result["translation_units"] = sorted(str(p) for p in paths
            if p.name in {"Alias.cpp", "Allocation.cpp", "MemoryInplace.cpp", "AllocateXPUSharedMemory.cpp"})
    return result


def read_offsets(dump):
    return [int(x) for x in re.findall(
        r"\bttg\.local_alloc\b[^\n]*?\ballocation\.offset\s*=\s*(-?\d+)", dump)]


def classify(case, total, offsets):
    if case not in CASES:
        raise ValueError(case)
    if total is None or len(offsets) != 2:
        return "unobserved"
    a, b = offsets
    if min(a, b) < 0 or max(a, b) + 512 > total:
        return "out_of_bounds"
    if case == "disjoint":
        return "pass" if a == b else "reuse_not_observed"
    return "pass" if abs(a - b) >= 512 else "unsafe_overlap"


def probe(arm, src, out):
    # Keep native crashes and unsupported bindings inside one subprocess.
    try:
        import triton
        from triton._C import libtriton
        from triton._C.libtriton import ir, passes
        if arm == "xpu":
            from triton._C.libtriton import xpu
            add_pass = xpu.passes.ttxpuir.add_allocate_xpu_shared_memory
        else:
            add_pass = passes.ttgpuir.add_allocate_shared_memory
    except (ImportError, AttributeError, OSError) as err:
        print(err, file=sys.stderr)
        return 77
    lib = Path(libtriton.__file__)
    write_json(out / "binding.json", {"version": getattr(triton, "__version__", None),
                                     "path": str(lib), "sha256": digest(lib)})
    ctx = ir.context()
    ir.load_dialects(ctx)
    if arm == "xpu":
        xpu.load_dialects(ctx)
    mod = ir.parse_mlir_module(str(src), ctx)
    pm = ir.pass_manager(ctx)
    add_pass(pm)
    pm.run(mod, "f08_" + arm)
    dump = mod.str()
    (out / "after.mlir").write_text(dump)
    offsets = read_offsets(dump)
    total = mod.get_int_attr("ttg.shared")
    write_json(out / "observed.json", {"total": total, "offsets": offsets})
    return 0


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def run_one(run, case, arm):
    out = run / case / arm
    out.mkdir(parents=True)
    src = HERE / "cases" / (case + ".mlir")
    replay = out / "input.mlir"
    replay.write_bytes(src.read_bytes())
    argv = [sys.executable, "-B", str(Path(__file__).resolve()), "--probe", arm,
            "--input", str(replay), "--out", str(out)]
    with (out / "stdout.log").open("wb") as stdout, (out / "stderr.log").open("wb") as stderr:
        try:
            code = subprocess.run(argv, cwd=out, stdout=stdout, stderr=stderr, timeout=90).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    state = "blocked" if code == 77 else "error"
    data = {"total": None, "offsets": []}
    if code == 0 and (out / "observed.json").exists():
        data = json.loads((out / "observed.json").read_text())
        state = classify(case, **data)
    row = dict(case=case, arm=arm, status=state, code=code,
               input_sha256=digest(replay), **data)
    write_json(out / "result.json", dict(row, command=argv))
    return row


def summarize(run, rows, missing):
    with (run / "matrix.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    groups = collections.defaultdict(list)
    lines = ["# F08 allocation checks", "", "Source gaps: " + str(missing),
             "", "| Case | Pass | Status | Shared bytes | Offsets |",
             "|---|---|---|---|---|"]
    for row in rows:
        lines.append("| {case} | {arm} | {status} | {total} | {offsets} |".format(**row))
        if row["status"] != "pass":
            groups[row["status"]].append(row["case"] + "/" + row["arm"])
    pairs = {}
    for case in CASES:
        items = {r["arm"]: r for r in rows if r["case"] == case}
        if set(items) != set(ARMS) or len({r["input_sha256"] for r in items.values()}) != 1:
            groups["unpaired"].append(case)
            pairs[case] = "unpaired"
        elif any(r["status"] != "pass" for r in items.values()):
            pairs[case] = "not_validated"
        else:
            pairs[case] = "invariants_pass"
    write_json(run / "pairs.json", pairs)
    write_json(run / "groups.json", groups)
    lines += ["", "Static checks are E0. Passing IR checks are E1 only.",
              "No hardware, end-to-end or performance claim."]
    (run / "summary.md").write_text("\n".join(lines) + "\n")
    return 1 if missing or groups else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--compdb", type=Path)
    p.add_argument("--source-only", action="store_true")
    p.add_argument("--probe", choices=ARMS, help=argparse.SUPPRESS)
    p.add_argument("--input", type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.probe:
        return probe(args.probe, args.input, args.out)
    args.out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run = Path(tempfile.mkdtemp(prefix=stamp + "-", dir=args.out.resolve()))
    print(run, flush=True)
    audit = source_audit(args.compdb)
    missing = sum(len(r["missing"]) for r in audit["files"].values())
    write_json(run / "run.json", dict(run_id=run.name, head=git("rev-parse", "HEAD"),
        branch=git("branch", "--show-current"), dirty=bool(git("status", "--porcelain")),
        python=sys.version, platform=platform.platform(), command=sys.argv,
        tool_sha256=digest(Path(__file__)), source=audit, source_only=args.source_only))
    print("E0 missing source markers:", missing)
    if args.source_only:
        return int(bool(missing))
    rows = [run_one(run, case, arm) for case in CASES for arm in ARMS]
    result = summarize(run, rows, missing)
    print((run / "summary.md").read_text())
    return result


if __name__ == "__main__":
    sys.exit(main())
