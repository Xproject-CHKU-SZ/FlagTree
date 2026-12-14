"""Explicit runtime identity for the PPU baseline and CUDA-compatible KLX XPU."""
from __future__ import annotations

import hashlib
import importlib.metadata
import inspect
from contextlib import nullcontext
from pathlib import Path


def inspect_compile_entry(torch):
    """Fail closed when a vendor shim turns torch.compile into a no-op."""
    entry = inspect.unwrap(torch.compile)
    observed = {"module": entry.__module__, "name": entry.__name__,
                "file": inspect.getsourcefile(entry)}
    if "empty_decorator" in observed["name"]:
        raise RuntimeError("torch.compile is a vendor no-op; set XMLIR_ENABLE_MOCK_TORCH_COMPILE=false before importing Torch")
    return observed


def validate_compile_evidence(evidence):
    """A compile API call alone is not proof that Inductor ran."""
    if (not isinstance(evidence, dict) or evidence.get("backend") != "inductor"
            or evidence.get("fullgraph") is not True or evidence.get("dynamic") is not True
            or evidence.get("backend_invocations", 0) < 1
            or evidence.get("successful_compilations", 0) < 1):
        raise ValueError("A successful fullgraph Inductor backend invocation is required")


def compile_with_evidence(module, torch, *, options=None):
    """Delegate unchanged to Inductor and record actual backend invocation."""
    entry = inspect_compile_entry(torch)
    from torch._dynamo.backends.registry import lookup_backend

    delegate = lookup_backend("inductor")
    evidence = {"entry": entry, "backend": "inductor", "fullgraph": True, "dynamic": True,
                "backend_invocations": 0, "successful_compilations": 0}

    def backend(graph_module, example_inputs, **kwargs):
        evidence["backend_invocations"] += 1
        # torch.compile passes custom-backend options as a nested dictionary;
        # Inductor's compile_fx accepts the same settings as config_patches.
        requested_options = kwargs.pop("options", None)
        if requested_options:
            kwargs["config_patches"] = {**kwargs.get("config_patches", {}), **requested_options}
        result = delegate(graph_module, example_inputs, **kwargs)
        evidence["successful_compilations"] += 1
        return result

    return torch.compile(module, backend=backend, fullgraph=True, dynamic=True,
                         options=options), evidence


def export_runtime_context(platform, disable_fake_tensor_cache, torch):
    """Opt-in workaround for the reproduced Torch2.9 symbolic proxy cache bug.

    This controls export memoization only, not guards, decomposition or the
    compiled runtime. The normal configuration is restored on every exit.
    """
    if not disable_fake_tensor_cache:
        return nullcontext()
    if platform != "kunlun_xpu" or not torch.__version__.split("+")[0].startswith("2.9."):
        raise ValueError("Export cache workaround is qualified only for XPU Torch2.9")
    return torch._dynamo.config.patch(fake_tensor_cache_enabled=False)


def validate_runtime_identity(platform, observed):
    """Validate recorded identity without importing Torch in evidence auditors."""
    if platform not in {"ppu", "kunlun_xpu"}:
        raise ValueError(f"Unregistered migration platform: {platform}")
    if not observed.get("cuda_available"):
        raise ValueError("CUDA-compatible device runtime is not available")
    if platform == "ppu":
        if observed.get("device_name") != "PPU-ZW810E":
            raise ValueError("Expected a visible PPU-ZW810E")
    else:
        driver_hash = observed.get("driver_sha256", "")
        if (observed.get("driver_module") != "triton.backends.xpu.driver"
                or observed.get("driver_class") != "XPUDriver"
                or observed.get("target_backend") not in {"xpu", "cuda"}
                or not observed.get("target_arch")
                or "+xpu3.6" not in observed.get("flagtree_version", "")
                or len(driver_hash) != 64
                or any(c not in "0123456789abcdef" for c in driver_hash)):
            raise ValueError("Expected a verified FlagTree XPU3.6 driver/distribution identity")
    return {**observed, "platform": platform}


def inspect_runtime_identity(platform, device, torch, triton):
    """Record the driver actually selected by the installed Triton runtime."""
    if torch.device(device).type != "cuda":
        raise ValueError("This migration adapter requires a CUDA-compatible device")
    if not torch.cuda.is_available():
        raise ValueError("CUDA-compatible device runtime is not available")
    observed = {"cuda_available": True, "device_name": torch.cuda.get_device_name(device)}
    if platform == "kunlun_xpu":
        driver = triton.runtime.driver.active
        target = driver.get_current_target()
        driver_class = type(driver)
        file = Path(inspect.getfile(driver_class)).resolve()
        observed.update(
            driver_module=driver_class.__module__, driver_class=driver_class.__name__,
            driver_path=str(file), driver_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
            target_backend=str(target.backend), target_arch=str(target.arch),
            flagtree_version=importlib.metadata.version("flagtree"),
        )
    return validate_runtime_identity(platform, observed)
