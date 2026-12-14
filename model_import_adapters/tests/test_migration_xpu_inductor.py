"""Synthetic runtime binding tests; these are not hardware/model pass claims."""
from dataclasses import dataclass
import hashlib
from pathlib import Path
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from model_import_adapters.migration_xpu_inductor import (
    _attention_legality_context, bind_fp32_attention_legality, bind_xpu_runtime,
    validate_xpu_bridge_evidence, xpu_inductor_runtime_context)


@dataclass(frozen=True)
class Target:
    backend: str
    arch: int
    warp_size: int


class XpuInductorBridgeTests(unittest.TestCase):
    def setUp(self):
        self.target = Target("xpu", 3, 1)
        self.heuristics = SimpleNamespace(GPUTarget=Target)
        self.old_math = SimpleNamespace(__name__="triton.language.extra.libdevice")
        self.helpers = SimpleNamespace(libdevice=self.old_math)
        self.math = SimpleNamespace(__name__="triton.language.extra.xpu.libdevice")

    def context(self):
        return bind_xpu_runtime(self.heuristics, self.helpers, lambda: self.target, self.math, self.target)

    def test_actual_target_arch_and_warp_are_bound_and_restored(self):
        with self.context() as state:
            self.assertEqual(self.heuristics.GPUTarget("cuda", 86, 32), self.target)
            self.assertIs(self.helpers.libdevice, self.math)
        self.assertIs(self.heuristics.GPUTarget, Target)
        self.assertIs(self.helpers.libdevice, self.old_math)
        validate_xpu_bridge_evidence(state)

    def test_exception_restores_both_bindings(self):
        with self.assertRaisesRegex(RuntimeError, "sentinel"):
            with self.context() as state:
                raise RuntimeError("sentinel")
        self.assertTrue(state["restored"])
        self.assertIs(self.helpers.libdevice, self.old_math)
        self.assertIs(self.heuristics.GPUTarget, Target)

    def test_changed_target_is_rejected(self):
        with self.context():
            self.target = Target("xpu", 2, 1)
            with self.assertRaises(RuntimeError):
                self.heuristics.GPUTarget("cuda", 86, 32)

    def test_non_cuda_request_is_rejected(self):
        with self.context():
            with self.assertRaises(RuntimeError):
                self.heuristics.GPUTarget("hip", 90, 64)

    def test_nested_binding_is_rejected(self):
        with self.context():
            with self.assertRaises(RuntimeError):
                with self.context():
                    self.fail("Nested binding must be rejected")

    def test_malformed_binding_does_not_leak_lock(self):
        with self.assertRaises(AttributeError):
            with bind_xpu_runtime(SimpleNamespace(), self.helpers, lambda: self.target, self.math, self.target):
                self.fail("Malformed runtime must be rejected")
        with self.context():
            self.assertEqual(self.heuristics.GPUTarget("cuda", 86, 32), self.target)

    def test_unused_bridge_is_not_accepted_as_backend_evidence(self):
        with self.context() as state:
            pass
        with self.assertRaises(ValueError):
            validate_xpu_bridge_evidence(state)

    def test_disabled_path_does_not_import_torch_or_change_bindings(self):
        with xpu_inductor_runtime_context("ppu", False, None, None) as state:
            self.assertFalse(state["enabled"])
        self.assertIs(self.heuristics.GPUTarget, Target)

    def test_other_platform_or_version_is_rejected(self):
        for platform, version in [("ppu", "2.9.0"), ("kunlun_xpu", "2.10.0")]:
            with self.subTest(platform=platform, version=version):
                with self.assertRaises(ValueError):
                    xpu_inductor_runtime_context(platform, True, SimpleNamespace(__version__=version), SimpleNamespace(__version__="3.6.0"))


class XpuAttentionLegalityTests(unittest.TestCase):
    def _qualified_attention_modules(self, source_bytes=b"qualified attention source"):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        source = Path(temp.name) / "fuse_attention.py"
        source.write_bytes(source_bytes)
        fusion = SimpleNamespace(_sfdp_params_check=lambda match: True)
        torch = ModuleType("torch")
        torch.__version__ = "2.9.0+cu129"
        torch.float32 = "float32"
        fx_passes = ModuleType("torch._inductor.fx_passes")
        fx_passes.fuse_attention = fusion
        inductor = ModuleType("torch._inductor")
        inductor.fx_passes = fx_passes
        modules = {"torch": torch, "torch._inductor": inductor,
                   "torch._inductor.fx_passes": fx_passes}
        return temp, source, fusion, torch, modules

    def test_attention_patch_requires_matching_source_and_target(self):
        _temp, source, fusion, torch, modules = self._qualified_attention_modules()
        target = Target("xpu", 3, 1)
        module = __import__("model_import_adapters.migration_xpu_inductor", fromlist=["x"])
        with patch.object(module, "QUALIFIED_ATTENTION_SHA256",
                          hashlib.sha256(source.read_bytes()).hexdigest()):
            heuristics = SimpleNamespace(__name__="torch._inductor.runtime.triton_heuristics")
            with patch.dict("sys.modules", modules), patch("model_import_adapters.migration_xpu_inductor.inspect.getsourcefile", return_value=str(source)):
                with _attention_legality_context(heuristics, target) as state:
                    value = SimpleNamespace(dtype="float32", device=SimpleNamespace(type="cuda"), shape=(1, 8))
                    match = SimpleNamespace(kwargs={"query": SimpleNamespace(meta={"val": value})})
                    self.assertFalse(fusion._sfdp_params_check(match))
                self.assertTrue(state["restored"])
        self.assertTrue(callable(fusion._sfdp_params_check))

    def test_attention_patch_rejects_unqualified_source_target_or_torch(self):
        _temp, source, _fusion, torch, modules = self._qualified_attention_modules()
        target = Target("xpu", 3, 1)
        module = __import__("model_import_adapters.migration_xpu_inductor", fromlist=["x"])
        heuristics = SimpleNamespace(__name__="torch._inductor.runtime.triton_heuristics")
        with patch.object(module, "QUALIFIED_ATTENTION_SHA256", "0" * 64):
            with patch.dict("sys.modules", modules), patch("model_import_adapters.migration_xpu_inductor.inspect.getsourcefile", return_value=str(source)):
                with self.assertRaisesRegex(ValueError, "source"):
                    _attention_legality_context(heuristics, target)
        with patch.object(module, "QUALIFIED_ATTENTION_SHA256",
                          hashlib.sha256(source.read_bytes()).hexdigest()):
            wrong_target = Target("cuda", 86, 32)
            with patch.dict("sys.modules", modules), patch("model_import_adapters.migration_xpu_inductor.inspect.getsourcefile", return_value=str(source)):
                with self.assertRaisesRegex(ValueError, "target/version"):
                    _attention_legality_context(heuristics, wrong_target)
                torch.__version__ = "2.10.0"
                with self.assertRaisesRegex(ValueError, "target/version"):
                    _attention_legality_context(heuristics, target)

    def test_only_fp32_cuda_substitution_is_rejected(self):
        calls = []

        def original(match):
            calls.append(match)
            return True

        fusion = SimpleNamespace(_sfdp_params_check=original)
        with bind_fp32_attention_legality(fusion, "float32") as state:
            for dtype, device, accepted in [("float32", "cuda", False),
                                             ("float16", "cuda", True),
                                             ("float32", "cpu", True)]:
                value = SimpleNamespace(dtype=dtype, device=SimpleNamespace(type=device), shape=(1, 12, 8, 64))
                match = SimpleNamespace(kwargs={"query": SimpleNamespace(meta={"val": value})})
                self.assertEqual(fusion._sfdp_params_check(match), accepted)
        self.assertEqual(len(calls), 3)
        self.assertEqual(len(state["rejected_substitutions"]), 1)
        self.assertTrue(state["restored"])
        self.assertIs(fusion._sfdp_params_check, original)

    def test_upstream_rejection_remains_rejected(self):
        original = lambda match: False
        fusion = SimpleNamespace(_sfdp_params_check=original)
        with bind_fp32_attention_legality(fusion, "float32") as state:
            self.assertFalse(fusion._sfdp_params_check(SimpleNamespace(kwargs={})))
        self.assertEqual(state["rejected_substitutions"], [])
        self.assertIs(fusion._sfdp_params_check, original)

    def test_exception_restores_original_check(self):
        original = lambda match: True
        fusion = SimpleNamespace(_sfdp_params_check=original)
        with self.assertRaisesRegex(RuntimeError, "sentinel"):
            with bind_fp32_attention_legality(fusion, "float32") as state:
                raise RuntimeError("sentinel")
        self.assertTrue(state["restored"])
        self.assertIs(fusion._sfdp_params_check, original)

    def test_unrestored_attention_context_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "attention legality"):
            validate_xpu_bridge_evidence({"attention_legality": {"enabled": True, "restored": False}})


if __name__ == "__main__":
    unittest.main()
