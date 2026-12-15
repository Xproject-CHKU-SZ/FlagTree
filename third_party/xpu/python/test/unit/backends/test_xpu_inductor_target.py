"""Only resolve Torch's compatibility target against an active KL3 XPU driver."""
import pytest
from triton.backends.compiler import GPUTarget
from triton.backends.xpu.compiler import XPUBackend
from triton.backends.xpu.driver import XPUDriver
from triton.runtime import driver


@pytest.mark.parametrize("request_target", [("cuda", 86, 32), ("cuda", 80, 32), ("xpu", 3, 1), ("cuda", 86, 1)])
@pytest.mark.parametrize("actual", [("cuda", 3, 1), ("xpu", 3, 1), ("cuda", 4, 1), ("cuda", 3, 32), None])
def test_inductor_target(monkeypatch, request_target, actual):
    device = object.__new__(XPUDriver) if actual is not None else object()
    calls = []
    if actual is not None:
        def current():
            calls.append(True)
            return GPUTarget(*actual)
        monkeypatch.setattr(device, "get_current_target", current)
    monkeypatch.setattr(driver, "_active", device)
    request_target = GPUTarget(*request_target)
    target = XPUBackend(request_target).target
    check = request_target == GPUTarget("cuda", 86, 32) and actual is not None
    assert target == (GPUTarget(*actual) if check and actual[1:] == (3, 1) else request_target)
    assert len(calls) == int(check)
