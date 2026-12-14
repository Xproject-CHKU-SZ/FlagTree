from __future__ import annotations

import sys
import unittest
from types import ModuleType, SimpleNamespace
from typing import NamedTuple
from unittest.mock import patch

from model_import_adapters.compiled_execution import _xpu_inductor_device_properties_context


class _Properties(NamedTuple):
    cc: int
    major: int | None


class _DeviceProperties:
    @classmethod
    def create(cls, device):
        return _Properties(cc=86, major=8)


def _runtime_modules(backend: str, arch: int):
    torch_module = ModuleType("torch")
    inductor_module = ModuleType("torch._inductor")
    runtime_module = ModuleType("torch._inductor.runtime")
    hints_module = ModuleType("torch._inductor.runtime.hints")
    hints_module.DeviceProperties = _DeviceProperties
    runtime_module.hints = hints_module
    inductor_module.runtime = runtime_module
    torch_module._inductor = inductor_module

    triton_module = ModuleType("triton")
    triton_runtime_module = ModuleType("triton.runtime")
    triton_runtime_module.driver = SimpleNamespace(
        active=SimpleNamespace(
            get_current_target=lambda: SimpleNamespace(backend=backend, arch=arch)
        )
    )
    triton_module.runtime = triton_runtime_module
    return {
        "torch": torch_module,
        "torch._inductor": inductor_module,
        "torch._inductor.runtime": runtime_module,
        "torch._inductor.runtime.hints": hints_module,
        "triton": triton_module,
        "triton.runtime": triton_runtime_module,
    }


class XpuInductorArchContextTests(unittest.TestCase):
    def test_xpu_context_maps_inductor_capability_to_triton_arch_and_restores(self) -> None:
        original_descriptor = _DeviceProperties.__dict__["create"]
        modules = _runtime_modules("xpu", 3)

        with patch.dict("os.environ", {"FLAGTREE_BACKEND": "xpu"}), patch.dict(sys.modules, modules):
            with _xpu_inductor_device_properties_context("cuda:0") as architecture:
                self.assertEqual(architecture, 3)
                properties = _DeviceProperties.create(SimpleNamespace(type="cuda", index=0))
                self.assertEqual(properties, _Properties(cc=3, major=None))

            self.assertIs(_DeviceProperties.__dict__["create"], original_descriptor)
            self.assertEqual(
                _DeviceProperties.create(SimpleNamespace(type="cuda", index=0)),
                _Properties(cc=86, major=8),
            )

    def test_xpu_context_leaves_other_backends_unchanged(self) -> None:
        original_descriptor = _DeviceProperties.__dict__["create"]
        with patch.dict("os.environ", {"FLAGTREE_BACKEND": "ppu"}):
            with _xpu_inductor_device_properties_context("cuda:0") as architecture:
                self.assertIsNone(architecture)
        self.assertIs(_DeviceProperties.__dict__["create"], original_descriptor)

    def test_xpu_context_rejects_cuda_capability_as_xpu_architecture(self) -> None:
        original_descriptor = _DeviceProperties.__dict__["create"]
        modules = _runtime_modules("xpu", 86)
        with patch.dict("os.environ", {"FLAGTREE_BACKEND": "xpu"}), patch.dict(sys.modules, modules):
            with self.assertRaisesRegex(RuntimeError, "arch=86"):
                with _xpu_inductor_device_properties_context("cuda:0"):
                    self.fail("unsupported architecture reached compile")
        self.assertIs(_DeviceProperties.__dict__["create"], original_descriptor)


if __name__ == "__main__":
    unittest.main()
