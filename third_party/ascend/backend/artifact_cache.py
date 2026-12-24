"""Opt-in, local Ascend artifact groups. Only for a trusted private cache."""

from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import warnings


def _checksum(data):
    return hashlib.sha256(data).hexdigest()


def _encode(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":")).encode("ascii")


class _InvalidGroup(ValueError):
    pass


def _name(value):
    if not isinstance(value, str) or not value or value in (".", "..") or Path(value).name != value or "\x00" in value:
        raise _InvalidGroup("invalid cache member name")
    return value


class _Writer:
    """The generation is invisible to readers until the index is replaced."""

    def __init__(self, directory):
        self.directory = directory
        self.checksums = {}

    def put(self, data, filename, binary=True):
        path = self.directory / _name(filename)
        body = data if isinstance(data, bytes) else str(data).encode("utf-8")
        self.checksums[filename] = _checksum(body)
        path.write_bytes(body)
        return str(path)

    def get_file(self, filename):
        return str(self.directory / _name(filename))


@contextmanager
def _locked(path):
    import fcntl

    with path.open("a+b") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


class ArtifactCache:
    """Use a separate index so ordinary FileCacheManager groups stay untouched."""

    def __init__(self, manager, metadata_name, binary_name, key, target):
        self.manager = manager
        self.root = Path(manager.cache_dir).resolve()
        self.metadata = _name(metadata_name)
        self.binary = _name(binary_name)
        self.key = key
        self.target = target
        self.index = self.root / ("__ascend_verified__" + metadata_name)

    def _snapshot(self, record):
        if not isinstance(record, dict) or record.get("version") != 1 or record.get("key") != self.key:
            raise _InvalidGroup("invalid cache record")
        directory = self.root / _name(record.get("generation"))
        if not directory.name.startswith("generation-") or directory.is_symlink() or not directory.is_dir():
            raise _InvalidGroup("invalid generation")
        hashes = record.get("sha256")
        if not isinstance(hashes, dict) or self.metadata not in hashes or self.binary not in hashes:
            raise _InvalidGroup("missing metadata or binary")
        paths, contents = {}, {}
        for name, expected in hashes.items():
            path = directory / _name(name)
            if path.is_symlink() or not path.is_file():
                raise _InvalidGroup("missing or invalid member " + name)
            body = path.read_bytes()
            if _checksum(body) != expected:
                raise _InvalidGroup("checksum mismatch for " + name)
            paths[name], contents[name] = str(path), body
        metadata = json.loads(contents[self.metadata])
        if not isinstance(metadata, dict) or metadata.get("hash") != self.key or metadata.get("target") != self.target:
            raise _InvalidGroup("kernel key or target mismatch")
        if not contents[self.binary]:
            raise _InvalidGroup("empty kernel binary")
        return paths, contents

    def _read(self, warn):
        if not self.index.exists():
            return None
        try:
            if self.index.is_symlink() or not self.index.is_file():
                raise _InvalidGroup("invalid index")
            envelope = json.loads(self.index.read_bytes())
            if not isinstance(envelope, dict) or "record" not in envelope:
                raise _InvalidGroup("missing index record")
            if envelope.get("checksum") != _checksum(_encode(envelope["record"])):
                raise _InvalidGroup("damaged index")
            return self._snapshot(envelope["record"])
        except (ValueError, FileNotFoundError, NotADirectoryError, RecursionError) as exc:
            if warn:
                warnings.warn(f"Invalid Ascend cache for {self.metadata}: {exc}. Recompiling.", RuntimeWarning)
            return None

    def get_or_build(self, build, load, *, force=False):
        if not force:
            group = self._read(warn=True)
            if group is not None:
                return load(*group), True
        with _locked(self.root / ".ascend-compile.lock"):
            if not force:
                group = self._read(warn=False)
                if group is not None:
                    return load(*group), True
            directory = Path(tempfile.mkdtemp(prefix="generation-", dir=self.root))
            try:
                writer = _Writer(directory)
                build(writer)
                record = dict(version=1, key=self.key, generation=directory.name, sha256=writer.checksums)
                kernel = load(*self._snapshot(record))
                envelope = dict(record=record, checksum=_checksum(_encode(record)))
            except BaseException:
                shutil.rmtree(directory, ignore_errors=True)
                raise
            # FileCacheManager.put atomically replaces one file. Keep older
            # generations alive for readers that already opened the old index.
            self.manager.put(_encode(envelope), self.index.name)
            return kernel, False
