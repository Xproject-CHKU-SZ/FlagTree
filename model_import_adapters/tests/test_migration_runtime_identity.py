"""Device names alone must never qualify a CUDA-compatible XPU runtime."""
import importlib.util
import os
from pathlib import Path
import unittest
from contextlib import contextmanager
from types import SimpleNamespace


class MigrationRuntimeIdentityTests(unittest.TestCase):
    def setUp(self):
        root = Path(os.environ.get("MIGRATION_REPO", Path(__file__).parents[2]))
        file = root / "model_import_adapters/src/model_import_adapters/migration_runtime.py"
        spec = importlib.util.spec_from_file_location("migration_runtime_fixture", file)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.observed = {
            "cuda_available": True, "device_name": "GPU",
            "driver_module": "triton.backends.xpu.driver", "driver_class": "XPUDriver",
            "target_backend": "xpu", "target_arch": "3",
            "flagtree_version": "0.6.1+xpu3.6", "driver_sha256": "a" * 64,
        }

    def test_generic_gpu_name_needs_xpu_driver_and_distribution(self):
        result = self.module.validate_runtime_identity("kunlun_xpu", self.observed)
        self.assertEqual(result["platform"], "kunlun_xpu")
        self.assertEqual(result["device_name"], "GPU")

    def test_cuda_target_alias_still_needs_xpu_driver(self):
        self.observed["target_backend"] = "cuda"
        self.module.validate_runtime_identity("kunlun_xpu", self.observed)
        self.observed["driver_module"] = "triton.backends.nvidia.driver"
        with self.assertRaisesRegex(ValueError, "XPU"):
            self.module.validate_runtime_identity("kunlun_xpu", self.observed)

    def test_ppu_default_does_not_accept_xpu(self):
        with self.assertRaisesRegex(ValueError, "PPU"):
            self.module.validate_runtime_identity("ppu", self.observed)

    def test_ppu_identity_remains_supported(self):
        self.observed.update(device_name="PPU-ZW810E", driver_module="triton.backends.ppu.driver",
                             driver_class="PPUDriver", target_backend="cuda",
                             flagtree_version="0.6.1+ppu3.6")
        self.module.validate_runtime_identity("ppu", self.observed)

    def test_wrong_distribution_and_missing_hash_rejected(self):
        for field, value in [("flagtree_version", "0.6.1+ppu3.6"),
                             ("driver_sha256", ""), ("cuda_available", False)]:
            with self.subTest(field=field):
                changed = {**self.observed, field: value}
                with self.assertRaises(ValueError):
                    self.module.validate_runtime_identity("kunlun_xpu", changed)

    def test_unknown_platform_rejected(self):
        with self.assertRaises(ValueError):
            self.module.validate_runtime_identity("unknown", self.observed)

    def test_vendor_empty_compile_is_rejected(self):
        def empty_decorator(*args, **kwargs):
            return args[0]
        with self.assertRaisesRegex(RuntimeError, "no-op"):
            self.module.inspect_compile_entry(SimpleNamespace(compile=empty_decorator))

    def test_compile_invocation_without_success_is_rejected(self):
        evidence = {"backend": "inductor", "fullgraph": True, "dynamic": True,
                    "backend_invocations": 1, "successful_compilations": 0}
        with self.assertRaises(ValueError):
            self.module.validate_compile_evidence(evidence)
        evidence["successful_compilations"] = 1
        self.module.validate_compile_evidence(evidence)

    def test_custom_backend_options_are_forwarded_as_inductor_config_patches(self):
        from unittest.mock import patch
        import sys
        from types import ModuleType
        registry = ModuleType("torch._dynamo.backends.registry")
        calls = []
        registry.lookup_backend = lambda name: lambda graph, inputs, **kwargs: calls.append(kwargs) or "compiled"

        def compile_entry(module, *, backend, fullgraph, dynamic, options):
            return backend("graph", ["input"], options=options)

        with patch.dict(sys.modules, {"torch._dynamo.backends.registry": registry}):
            result, evidence = self.module.compile_with_evidence(
                object(), SimpleNamespace(compile=compile_entry), options={"pattern_matcher": False})
        self.assertEqual(result, "compiled")
        self.assertEqual(calls, [{"config_patches": {"pattern_matcher": False}}])
        self.module.validate_compile_evidence(evidence)

    def test_vendor_import_hook_wrapper_needs_backend_gate_not_name_rejection(self):
        def wrapper(*args, **kwargs):
            return args[0]
        wrapper.__module__ = "torch_xmlir.symbrewrite.plugins.torch.mock_torch"
        self.assertEqual(self.module.inspect_compile_entry(SimpleNamespace(compile=wrapper))["name"], "wrapper")
        with self.assertRaises(ValueError):
            self.module.validate_compile_evidence({"backend_invocations": 0})

    def test_export_cache_is_explicit_scoped_and_restored(self):
        state = {"enabled": True}

        @contextmanager
        def patch(*, fake_tensor_cache_enabled):
            before = state["enabled"]
            state["enabled"] = fake_tensor_cache_enabled
            try:
                yield
            finally:
                state["enabled"] = before

        torch = SimpleNamespace(__version__="2.9.0+cu129",
                                _dynamo=SimpleNamespace(config=SimpleNamespace(patch=patch)))
        with self.module.export_runtime_context("kunlun_xpu", False, torch):
            self.assertTrue(state["enabled"])
        with self.assertRaisesRegex(RuntimeError, "export failed"):
            with self.module.export_runtime_context("kunlun_xpu", True, torch):
                self.assertFalse(state["enabled"])
                raise RuntimeError("export failed")
        self.assertTrue(state["enabled"])

    def test_export_cache_workaround_rejects_unqualified_platform_or_version(self):
        for platform, version in [("ppu", "2.9.0"), ("kunlun_xpu", "2.10.0")]:
            with self.subTest(platform=platform, version=version), self.assertRaises(ValueError):
                self.module.export_runtime_context(platform, True, SimpleNamespace(__version__=version))


if __name__ == "__main__":
    unittest.main()
