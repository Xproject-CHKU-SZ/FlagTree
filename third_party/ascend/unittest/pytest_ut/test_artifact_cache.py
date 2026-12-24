"""File-cache tests without a device or compiler process."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock

from triton.backends.ascend.artifact_cache import ArtifactCache
from triton.runtime.cache import FileCacheManager


class ArtifactCacheTest(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        manager = object.__new__(FileCacheManager)
        manager.cache_dir = temp.name
        manager.lock_path = str(self.root / "lock")
        self.cache = ArtifactCache(manager, "k.json", "k.npubin", "key", {"backend": "npu"})
        self.build = Mock(side_effect=self.compile_group)

    def compile_group(self, writer):
        writer.put("source", "k.source")
        writer.put(b"executable", "k.npubin")
        writer.put(json.dumps(dict(hash="key", target={"backend": "npu"})), "k.json")

    @staticmethod
    def load(paths, contents):
        return paths, contents["k.npubin"]

    def run_cache(self, hit, force=False):
        (paths, binary), actual = self.cache.get_or_build(self.build, self.load, force=force)
        self.assertIs(actual, hit)
        self.assertEqual(binary, b"executable")
        return paths

    def test_reuse_and_forced_recompile(self):
        first = self.run_cache(False)
        self.assertEqual(first, self.run_cache(True))
        new = self.run_cache(False, force=True)
        self.assertNotEqual(first, new)
        self.assertEqual(self.run_cache(True), new)
        self.assertEqual(Path(first["k.npubin"]).read_bytes(), b"executable")
        self.assertEqual(self.build.call_count, 2)

    def test_rebuild_modified_or_missing_files_once(self):
        paths = self.run_cache(False)
        for member in ("k.npubin", "k.json", "k.source"):
            path = Path(paths[member])
            if member == "k.source":
                path.unlink()
            else:
                path.write_bytes(b"x" * path.stat().st_size)
            with self.assertWarns(RuntimeWarning):
                paths = self.run_cache(False)
            self.assertEqual(self.run_cache(True), paths)
        self.assertEqual(self.build.call_count, 4)

    def test_invalid_index_and_isolated_legacy_group(self):
        legacy = self.root / "__grp__k.json"
        legacy.write_bytes(b"legacy")
        for content in (b"{", b"[]", b'{"record": {}, "checksum": "bad"}', b"\xff"):
            self.cache.index.write_bytes(content)
            with self.assertWarns(RuntimeWarning):
                self.run_cache(False)
            self.run_cache(True)
        self.assertEqual(legacy.read_bytes(), b"legacy")

    def test_incomplete_or_wrong_generation_never_published(self):
        for key, backend, executable in (("wrong", "npu", b"x"), ("key", "cpu", b"x"), ("key", "npu", b""),
                                         ("key", "npu", None)):

            def build(writer):
                writer.put(json.dumps(dict(hash=key, target=dict(backend=backend))), "k.json")
                if executable is not None:
                    writer.put(executable, "k.npubin")

            with self.assertRaises(ValueError):
                self.cache.get_or_build(build, self.load)
            self.assertFalse(self.cache.index.exists())

    def test_writer_failure_preserves_previous_group(self):
        first = self.run_cache(False)

        def interrupted(writer):
            writer.put(b"partial", "k.npubin")
            raise RuntimeError("compiler interrupted")

        with self.assertRaisesRegex(RuntimeError, "compiler interrupted"):
            self.cache.get_or_build(interrupted, self.load, force=True)
        self.assertEqual(first, self.run_cache(True))
        self.assertEqual(len(list(self.root.glob("generation-*"))), 1)

    def test_loaded_bytes_are_snapshot_and_loader_failure_propagates(self):
        paths = self.run_cache(False)

        def load(paths, contents):
            Path(paths["k.npubin"]).write_bytes(b"changed")
            self.assertEqual(contents["k.npubin"], b"executable")
            raise RuntimeError("loader failed")

        with self.assertRaisesRegex(RuntimeError, "loader failed"):
            self.cache.get_or_build(self.build, load)
        self.assertEqual(self.build.call_count, 1)
        self.assertTrue(Path(paths["k.json"]).exists())

    def test_competing_writers_publish_once(self):
        ready = threading.Barrier(2)

        def run():
            ready.wait(timeout=10)
            return self.cache.get_or_build(self.build, self.load)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [job.result(timeout=20) for job in [pool.submit(run) for _ in range(2)]]
        self.assertEqual(sorted(hit for _, hit in results), [False, True])
        self.assertEqual(results[0][0], results[1][0])
        self.assertEqual(self.build.call_count, 1)
