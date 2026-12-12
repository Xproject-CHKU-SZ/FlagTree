"""Run with python3 -m unittest scripts.test_log_archive."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import log_archive as logs


class LogArchiveTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / "run.log"
        self.logical = logs.LogPath(self.path)
        self.packed = logs.archive(self.path)

    def test_round_trip(self):
        original = bytes(range(256)) * 8193
        self.path.write_bytes(original)
        stamp = self.path.stat().st_mtime_ns
        expected = len(original), hashlib.sha256(original).hexdigest()
        self.assertEqual(logs.pack(self.path), expected)
        self.assertFalse(self.path.exists())
        self.assertEqual(self.packed.stat().st_mtime_ns, stamp)
        self.assertTrue(self.logical.exists())
        self.assertTrue(self.logical.is_file())
        self.assertEqual(self.logical.read_bytes(), original)
        self.assertEqual(logs.pack(self.path), expected)
        with self.assertRaises(FileExistsError):
            self.logical.open("a")

    def test_mixed_and_conflict(self):
        self.path.write_text("original")
        logs.pack(self.path)
        self.path.write_text("newer")
        self.assertEqual(self.logical.read_text(), "newer")
        with self.assertRaises(FileExistsError):
            logs.pack(self.path)
        self.assertEqual(self.path.read_text(), "newer")
        self.assertEqual(logs.verify(self.path)[0], 8)
        self.assertEqual(list(self.logical.parent.glob("*.log")), [self.logical])

    def test_unsealed_and_empty(self):
        for name in logs.RUN_LOGS:
            (self.folder / name).write_bytes(b"")
        with self.assertRaises(ValueError):
            logs.pack_run(self.folder)
        self.assertTrue(self.path.exists())
        (self.folder / "exit.json").write_text('{"rc":1}')
        logs.pack_run(self.folder)
        for name in logs.RUN_LOGS:
            self.assertFalse((self.folder / name).exists())
            self.assertEqual((self.logical.parent / name).read_bytes(), b"")
        self.assertEqual(len(list(self.logical.parent.parent.glob(self.folder.name + "/status.json"))), 1)
        self.assertTrue((self.folder / "exit.json").is_file())

    def test_truncated_archive_never_removes_raw(self):
        self.path.write_bytes(b"do not delete")
        logs.pack(self.path, keep=True)
        self.packed.write_bytes(self.packed.read_bytes()[:-1])
        with self.assertRaises((EOFError, ValueError, subprocess.CalledProcessError)):
            logs.pack(self.path)
        self.assertEqual(self.path.read_bytes(), b"do not delete")

    def test_racing_writer(self):
        self.path.write_text("one")
        reader = logs._reader

        def changed(path):
            self.path.write_text("two")
            return reader(path)

        with patch.object(logs, "_reader", changed), self.assertRaises(RuntimeError):
            logs.pack(self.path)
        self.assertEqual(self.path.read_text(), "two")
        self.assertFalse(self.packed.exists())

    def test_legacy_command_and_new_data(self):
        self.path.write_text("log")
        logs.pack(self.path)
        with logs.materialize(self.path):
            self.assertEqual(self.path.read_text(), "log")
        self.assertFalse(self.path.exists())
        with logs.materialize(self.path):
            self.path.write_text("changed")
        self.assertEqual(self.path.read_text(), "changed")
        self.assertTrue(self.packed.exists())

    def test_cli_nonzero(self):
        command = [sys.executable, logs.__file__]
        status = subprocess.call(command + ["run", "--log", self.path, "--", sys.executable,
                                           "-c", "print('test'); raise SystemExit(7)"])
        self.assertEqual(status, 7)
        self.assertFalse(self.path.exists())
        self.assertEqual(subprocess.check_output(command + ["cat", self.path]), b"test\n")
        data = subprocess.check_output(command + ["with-raw", "--log", self.path, "--", "cat", self.path])
        self.assertEqual(data, b"test\n")
        self.assertFalse(self.path.exists())

    def test_no_symlinks_or_configuration(self):
        config = self.folder / "config.json"
        config.write_text("{}")
        self.path.symlink_to(config)
        for name in [config, self.path]:
            with self.assertRaises(ValueError):
                logs.pack(name)
        self.assertEqual(config.read_text(), "{}")


if __name__ == "__main__":
    unittest.main()
