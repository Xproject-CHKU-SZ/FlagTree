"""Ascend cache key tests. No device or compiler executable is needed."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from triton.backends.ascend import compiler, toolchain_digest as digest
from triton.backends.compiler import GPUTarget
from triton.runtime import cache

DIRECTORY = "TRITON_ASCEND_DIGEST_CACHE_DIR"
FINGERPRINT = "TRITON_ASCEND_TOOLCHAIN_FINGERPRINT"


class ToolchainTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.compiler = self.root / "compiler"
        self.compiler.write_bytes(b"v1")
        self.directory = self.root / "digests"
        self.directory.mkdir(mode=0o700)
        self.expected = hashlib.sha256(b"v1").hexdigest()

    def test_no_cache(self):
        self.assertEqual(digest.file_sha256(self.compiler), self.expected)
        self.assertEqual(digest.file_sha256(self.compiler, self.root / "missing"), self.expected)
        self.assertFalse((self.root / "missing").exists())

    def test_default_backend_hash(self):
        target = GPUTarget("npu", "test", 32)
        with patch.dict(os.environ, {DIRECTORY: "", FINGERPRINT: ""}), \
                patch.object(compiler, "_get_npucompiler_path", side_effect=AssertionError):
            self.assertEqual(compiler.AscendBackend(target).hash(), str(target))

    def test_fingerprint_and_replacement(self):
        target = GPUTarget("npu", "test", 32)
        with patch.dict(os.environ, {FINGERPRINT: "1", DIRECTORY: ""}), \
                patch.object(compiler, "_get_npucompiler_path", return_value=(self.compiler, {})):
            first = compiler.AscendBackend(target).hash()
            self.assertNotEqual(first, str(target))
            os.environ[DIRECTORY] = str(self.directory)
            os.environ.pop(FINGERPRINT)
            self.assertEqual(compiler.AscendBackend(target).hash(), first)
            replacement = self.root / "replacement"
            replacement.write_bytes(b"v2")
            replacement.replace(self.compiler)
            self.assertNotEqual(compiler.AscendBackend(target).hash(), first)
            self.assertEqual(digest.file_sha256(self.compiler, self.directory), hashlib.sha256(b"v2").hexdigest())

    def test_backend_routing(self):
        item = SimpleNamespace(hash=lambda: "test")
        with patch.dict(os.environ, {DIRECTORY: str(self.directory)}), \
                patch.object(cache, "triton_key", return_value="version") as key:
            for kind in ("cuda", "hip", "xpu", None, "npu"):
                backend = SimpleNamespace(hash=item.hash)
                if kind:
                    backend.target = SimpleNamespace(backend=kind)
                self.assertEqual(cache.get_cache_key(item, backend, item, {}), "version-test-test-test-[]")
                if kind == "npu":
                    key.assert_called_once_with(str(self.directory))
                else:
                    key.assert_called_once_with()
                key.reset_mock()


@unittest.skipUnless(os.name == "posix", "requires POSIX filesystem semantics")
class DigestCacheTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name).resolve()
        self.path = self.directory / "compiler"
        self.path.write_bytes(b"compiler")
        self.expected = hashlib.sha256(b"compiler").hexdigest()

    def check_digest(self):
        self.assertEqual(digest.file_sha256(self.path, self.directory), self.expected)

    def test_new_process_reuses_digest(self):
        self.check_digest()
        script = """
import importlib.util
import sys
from unittest.mock import patch
spec = importlib.util.spec_from_file_location("digest", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
with patch.object(mod, "_full_digest", side_effect=AssertionError):
    print(mod.file_sha256(*sys.argv[2:]))
"""
        result = subprocess.check_output(
            [sys.executable, "-I", "-S", "-B", "-c", script, digest.__file__,
             str(self.path),
             str(self.directory)], text=True)
        self.assertEqual(result.strip(), self.expected)

    def test_record_recovery(self):
        self.check_digest()
        record, = self.directory.glob("*.json")
        corrupt = json.loads(record.read_bytes())
        corrupt["digest"] = "0" * 64
        for data in (b"{", json.dumps(corrupt).encode(), b"[" * 2000, b"\xff" * 4097):
            record.write_bytes(data)
            with patch.object(digest, "_full_digest", wraps=digest._full_digest) as read:
                self.check_digest()
                self.check_digest()
                read.assert_called_once()

    def test_nonprivate_directory(self):
        self.directory.chmod(0o755)
        self.check_digest()
        self.assertFalse(list(self.directory.glob("*.json")))

    def test_busy_lock(self):
        import fcntl
        self.check_digest()
        record, = self.directory.glob("*.json")
        record.unlink()
        with Path(str(record) + ".lock").open("a") as holder:
            fcntl.flock(holder, fcntl.LOCK_EX)
            try:
                with patch.object(digest, "_LOCK_WAIT_SECONDS", 0):
                    self.check_digest()
                    self.assertFalse(record.exists())
            finally:
                fcntl.flock(holder, fcntl.LOCK_UN)
        self.check_digest()
        self.assertTrue(record.is_file())

    def test_change_during_hash(self):
        original = digest._full_digest

        def change_once(stream):
            value = original(stream)
            if self.path.stat().st_size == len(b"compiler"):
                self.path.write_bytes(b"new")
            return value

        with patch.object(digest, "_full_digest", change_once):
            actual = digest.file_sha256(self.path, self.directory)
        self.assertEqual(actual, hashlib.sha256(b"new").hexdigest())
        self.assertEqual(len(list(self.directory.glob("*.json"))), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
