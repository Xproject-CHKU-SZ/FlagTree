"""Explicit, qualified Torch2.9/XPU0.6.1 Inductor runtime integration.

Installed packages and canonical model graphs remain unchanged. The process
must be dedicated to one runner; compiler subprocesses are deliberately excluded.
"""
from __future__ import annotations

from contextlib import ExitStack, contextmanager, nullcontext
import hashlib
import inspect
from pathlib import Path
import threading

from .migration_runtime import inspect_runtime_identity

_LOCK = threading.Lock()
QUALIFIED_HEURISTICS_SHA256 = "0dd634ba30beddd0a4ea6f4ed0bdaf24ecc4d92071e0bc11ad4b070715157662"
QUALIFIED_ATTENTION_SHA256 = "0b8d328aaf9f2401c47d1aa9546745567e2069b293d49f6ebff47552cb413a1d"


@contextmanager
def bind_fp32_attention_legality(fusion, fp32):
    """Keep FP32 ATen attention when XPU's fused substitution loses accuracy.

    This is a target capability check, not a global pattern-matcher switch.
    Other dtypes, devices, and patterns still delegate to Inductor unchanged.
    """
    original = fusion._sfdp_params_check
    state = {"enabled": True, "rejected_substitutions": [], "restored": False}

    def qualified(match):
        if not original(match):
            return False
        query = match.kwargs["query"].meta["val"]
        if query.dtype == fp32 and query.device.type == "cuda":
            state["rejected_substitutions"].append({
                "dtype": str(query.dtype), "shape": [str(dim) for dim in query.shape],
                "reason": "XPU3 efficient-attention FP32 substitution exceeds numerical tolerance"})
            return False
        return True

    try:
        fusion._sfdp_params_check = qualified
        yield state
    finally:
        fusion._sfdp_params_check = original
        state["restored"] = fusion._sfdp_params_check is original


def _attention_legality_context(heuristics, target):
    # Synthetic binding tests do not import a hardware runtime.
    if getattr(heuristics, "__name__", None) != "torch._inductor.runtime.triton_heuristics":
        return nullcontext({"enabled": False, "restored": True})
    import torch
    from torch._inductor.fx_passes import fuse_attention

    if (_target_dict(target) != {"backend": "xpu", "arch": 3, "warp_size": 1}
            or torch.__version__.split("+")[0] != "2.9.0"):
        raise ValueError("Unqualified target/version for XPU attention legality")
    file = Path(inspect.getsourcefile(fuse_attention))
    if hashlib.sha256(file.read_bytes()).hexdigest() != QUALIFIED_ATTENTION_SHA256:
        raise ValueError("Unqualified TorchInductor attention fusion source")
    return bind_fp32_attention_legality(fuse_attention, torch.float32)


def _target_dict(target):
    return {"backend": target.backend, "arch": target.arch, "warp_size": target.warp_size}


@contextmanager
def bind_xpu_runtime(heuristics, helpers, target_provider, libdevice, target):
    """Bind actual target and vendor math functions, then restore on all exits."""
    original_target = heuristics.GPUTarget
    original_math = helpers.libdevice
    state = {"enabled": True, "selected_target": _target_dict(target), "target_bindings": [],
             "original_libdevice": original_math.__name__, "selected_libdevice": libdevice.__name__,
             "restored": False, "modified_installed_files": False}
    if not _LOCK.acquire(blocking=False):
        raise RuntimeError("XPU Inductor bridge requires a dedicated, non-nested runner")

    def selected_target(backend, arch, warp_size):
        requested = original_target(backend, arch, warp_size)
        current = target_provider()
        if backend != "cuda" or current != target:
            raise RuntimeError("Unqualified source target or changed selected XPU target")
        state["target_bindings"].append({"requested": _target_dict(requested), "selected": _target_dict(current)})
        return current

    try:
        heuristics.GPUTarget = selected_target
        helpers.libdevice = libdevice
        with ExitStack() as stack:
            state["attention_legality"] = stack.enter_context(_attention_legality_context(heuristics, target))
            yield state
    finally:
        heuristics.GPUTarget = original_target
        helpers.libdevice = original_math
        state["restored"] = heuristics.GPUTarget is original_target and helpers.libdevice is original_math
        _LOCK.release()


def xpu_inductor_runtime_context(platform, enabled, torch, triton):
    """Opt in only for the exact locally tested legacy XPU runtime family."""
    if not enabled:
        return nullcontext({"enabled": False, "restored": True})
    if (platform != "kunlun_xpu" or torch.__version__.split("+")[0] != "2.9.0"
            or triton.__version__ != "3.6.0"):
        raise ValueError("Legacy XPU Inductor bridge is qualified only for XPU Torch2.9.0/Triton3.6.0")
    identity = inspect_runtime_identity(platform, "cuda:0", torch, triton)
    if identity["flagtree_version"] != "0.6.1+xpu3.6" or identity["target_arch"] != "3":
        raise ValueError("Legacy XPU bridge requires the qualified FlagTree0.6.1/arch3 runtime")
    from torch._inductor import config
    from torch._inductor.runtime import triton_helpers, triton_heuristics
    from triton.language.extra.xpu import libdevice

    if config.compile_threads != 1:
        raise ValueError("Set TORCHINDUCTOR_COMPILE_THREADS=1 before importing Torch; bridge is not inherited by compile workers")
    file = Path(inspect.getsourcefile(triton_heuristics))
    if hashlib.sha256(file.read_bytes()).hexdigest() != QUALIFIED_HEURISTICS_SHA256:
        raise ValueError("Unqualified TorchInductor runtime source; use a separately qualified integration")
    target_provider = triton.runtime.driver.active.get_current_target
    target = target_provider()
    if _target_dict(target) != {"backend": "xpu", "arch": 3, "warp_size": 1}:
        raise ValueError("Unexpected selected XPU target for the legacy bridge")
    return bind_xpu_runtime(triton_heuristics, triton_helpers, target_provider, libdevice, target)


def validate_xpu_bridge_evidence(state):
    expected = {"backend": "xpu", "arch": 3, "warp_size": 1}
    attention = state.get("attention_legality", {})
    if attention.get("enabled") and attention.get("restored") is not True:
        raise ValueError("XPU attention legality context restoration is unproven")
    if (state.get("enabled") is not True or state.get("restored") is not True
            or state.get("modified_installed_files") is not False
            or state.get("selected_target") != expected
            or state.get("selected_libdevice") != "triton.language.extra.xpu.libdevice"
            or not state.get("target_bindings")):
        raise ValueError("XPU bridge identity, actual use or restoration is unproven")
    for row in state["target_bindings"]:
        if row.get("requested", {}).get("backend") != "cuda" or row.get("selected") != expected:
            raise ValueError("XPU bridge target binding drift")
