"""Pair an immutable bucket runtime with a validated FlagTree compiler library."""
import copy
import hashlib
import json
from scripts.log_archive import LogPath as Path

LIBRARY = "_C/libtriton.so"


def _bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def _require(condition, detail):
    if not condition:
        raise ValueError(detail)


def compiler_overlay(release, runtime, handoff, expected_stock):
    """Return amended manifests only. Never change the old package or the kernel search policy."""
    release = Path(release)
    stock_bytes = (release / "stock.json").read_bytes()
    _require(hashlib.sha256(stock_bytes).hexdigest() == expected_stock, "unrecognized source package")
    stock = json.loads(stock_bytes)
    _require(stock["generated_kernels"] and not stock["delegate"] and not stock["flag_gems"],
             "unexpected operator provider")
    for name, digest in stock["files"].items():
        _require(hashlib.sha256((release / name).read_bytes()).hexdigest() == digest, name)
    backend = json.loads((release / "native-files.json").read_bytes())
    old = backend[LIBRARY]
    _require(old == stock["pins"]["native_sha256"] == stock["environment"]["F06_EXPECTED_NATIVE_SHA256"],
             "inconsistent historical native identity")
    _require(all(runtime["triton/" + key] == digest for key, digest in backend.items()),
             "runtime files disagree with the bucket package")
    new = handoff["lib_sha256"]
    _require(handoff["ready"] and new != old, "a different, verified compiler is required")
    _require(hashlib.sha256(Path(handoff["lib"]).read_bytes()).hexdigest() == new,
             "compiler differs from its handoff")
    backend[LIBRARY] = new
    files = copy.copy(runtime)
    files["triton/" + LIBRARY] = new
    stock["pins"]["native_sha256"] = new
    stock["environment"]["F06_EXPECTED_NATIVE_SHA256"] = new
    native = _bytes(backend)
    stock["files"]["native-files.json"] = hashlib.sha256(native).hexdigest()
    return {"stock.json": _bytes(stock), "native-files.json": native}, files


def task_overlay(release, expected_stock):
    """Opt in only while creating a separate evaluation release."""
    release = Path(release)
    data = (release / "stock.json").read_bytes()
    _require(hashlib.sha256(data).hexdigest() == expected_stock, "unexpected parent")
    stock = json.loads(data)
    _require(stock["environment"]["F06_ACCEPTANCE_POLICY"] == "a100_task_score"
             and stock["provider"] == "f06_bucket14" and not stock["flag_gems"]
             and not stock["delegate"], "expected an isolated bucket evaluation")
    for name, digest in stock["files"].items():
        _require(hashlib.sha256((release / name).read_bytes()).hexdigest() == digest, name)
    entry = (release / "bucket_entry.py").read_text()
    original = "from triton.experimental.graph_fusion._model import compile_model"
    bind = "meta = self.entries[label] = dict(method=method, pooled=pooled)"
    _require(entry.count(original) == entry.count(bind) == 1, "unexpected entry")
    entry = entry.replace(original, "from bucket_task import compile_for_task\n        from functools import partial")
    entry = entry.replace(bind, bind + "\n        compile_model = partial(compile_for_task, meta.setdefault('score_trials', []))")
    delta = {"bucket_entry.py": entry.encode(),
             "bucket_task.py": Path(__file__).with_name("bucket_task.py").read_bytes()}
    _require(not set(delta).intersection(json.loads((release / "runner-files.json").read_bytes())),
             "input runner identity must be preserved")
    stock["environment"]["F06_BUCKET_TRIAL"] = "after_strict_rejection"
    stock["files"].update({name: hashlib.sha256(value).hexdigest() for name, value in delta.items()})
    delta["stock.json"] = _bytes(stock)
    return delta
