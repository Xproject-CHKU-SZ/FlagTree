"""Lossless, adjacent Zstandard archives for completed FlagTree logs.

Use LogPath for logical reads, pathlib.Path for physical files. Writers own
their run directory and close the files before publishing or packing them.
"""
import argparse
import contextlib
import fcntl
import hashlib
import io
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

try:
    from compression import zstd
except ImportError:  # Older Python on the same workstation can use the CLI.
    zstd = None

RUN_LOGS = ("status.json", "monitor.jsonl", "run.log")
CHUNK = 1024 * 1024


def is_log(p):
    return p.name == "status.json" or p.suffix in (".log", ".jsonl")


def archive(p):
    return Path(str(p) + ".zst")


def _reader(p):
    if zstd:
        return zstd.open(p, "rb")
    tmp = tempfile.TemporaryFile()
    try:
        with p.open("rb") as src:
            subprocess.run(["zstd", "-qdc"], stdin=src, stdout=tmp, check=True)
        tmp.seek(0)
        return tmp
    except BaseException:
        tmp.close()
        raise


class LogPath(type(Path())):
    """A read-through Path. stat() identifies the physical file for cache invalidation."""

    def physical(self):
        raw = Path(self)
        return raw if not is_log(raw) or raw.exists() else archive(raw)

    def stat(self, **kwargs):
        if not kwargs.get("follow_symlinks", True):
            return super().stat(**kwargs)
        return self.physical().stat(**kwargs)

    def exists(self, **kwargs):
        return self.physical().exists(**kwargs)

    def is_file(self, **kwargs):
        return self.physical().is_file(**kwargs)

    def open(self, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
        if mode in ("r", "rt", "rb") and is_log(self):
            try:
                return super().open(mode, buffering, encoding, errors, newline)
            except FileNotFoundError:
                stream = _reader(archive(self))
                if mode == "rb":
                    return stream
                return io.TextIOWrapper(stream, encoding=encoding, errors=errors, newline=newline)
        if is_log(self) and archive(self).exists() and not Path(self).exists():
            raise FileExistsError(f"Sealed log, use a new run name: {self}")
        return super().open(mode, buffering, encoding, errors, newline)

    def glob(self, pattern, **kwargs):
        yield from super().glob(pattern, **kwargs)
        if is_log(Path(pattern)):
            for packed in super().glob(str(pattern) + ".zst", **kwargs):
                raw = packed.with_suffix("")
                if not Path(raw).exists():
                    yield raw


def _digest(stream, copy=None):
    sha = hashlib.sha256()
    size = 0
    for block in iter(lambda: stream.read(CHUNK), b""):
        sha.update(block)
        size += len(block)
        if copy is not None:
            copy.write(block)
    return size, sha.hexdigest()


def verify(p):
    """Read the actual archive, even while the original still exists."""
    with _reader(archive(p)) as stream:
        return _digest(stream)


def _stamp(s):
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def _sync(directory):
    fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextlib.contextmanager
def _temporary(p):
    with tempfile.NamedTemporaryFile(dir=p.parent, prefix=".log-", delete=False) as fp:
        path = Path(fp.name)
        try:
            yield fp, path
        finally:
            path.unlink(missing_ok=True)


def _seal(fp, metadata):
    fp.flush()
    os.fchmod(fp.fileno(), stat.S_IMODE(metadata.st_mode) & 0o777)
    os.utime(fp.fileno(), ns=(metadata.st_atime_ns, metadata.st_mtime_ns))
    os.fsync(fp.fileno())


def _publish(p, source, metadata, out):
    with _temporary(out) as (tmp, staged):
        if zstd:
            opts = {zstd.CompressionParameter.compression_level: 3,
                    zstd.CompressionParameter.checksum_flag: 1}
            with zstd.open(tmp, "wb", options=opts) as writer:
                # ZstdFile emits no frame if write() is never called.
                if not metadata.st_size:
                    writer.write(b"")
                original = _digest(source, writer)
        else:
            original = _digest(source)
            source.seek(0)
            subprocess.run(["zstd", "-q", "-3", "--check", "-c"],
                           stdin=source, stdout=tmp, check=True)
        _seal(tmp, metadata)
        with _reader(staged) as check:
            if _digest(check) != original:
                raise ValueError(f"Compressed log failed round trip: {p}")
        if _stamp(p.lstat()) != _stamp(metadata):
            raise RuntimeError(f"Log changed while compressing: {p}")
        os.link(staged, out)  # Atomic publication, never overwrite a competing archive.
    _sync(p.parent)
    return original


def pack(path, *, keep=False):
    """Pack a closed log. An existing archive must match before removing a raw copy."""
    p = Path(path)
    out = archive(p)
    if not is_log(p) or p.is_symlink() or out.is_symlink():
        raise ValueError(f"Expected a regular log path: {p}")
    if not p.exists() and out.is_file():
        return verify(p)
    st = p.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise ValueError(f"Refusing non-regular or hard-linked source: {p}")
    with p.open("rb") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if _stamp(os.fstat(stream.fileno())) != _stamp(st):
            raise RuntimeError(f"Log was replaced: {p}")
        if out.exists():
            before = _stamp(out.lstat())
            original = _digest(stream)
            if verify(p) != original or _stamp(out.lstat()) != before:
                raise FileExistsError(f"Conflicting archive, kept both files: {p}")
        else:
            original = _publish(p, stream, st, out)
        if not keep:
            if _stamp(p.lstat()) != _stamp(st) or not out.is_file():
                raise RuntimeError(f"Log changed before removal: {p}")
            p.unlink()
            _sync(p.parent)
        return original


def pack_run(directory):
    """Call only after the terminal receipt is published and all writers close."""
    folder = Path(directory)
    if not (folder / "exit.json").is_file():
        raise ValueError(f"Missing exit receipt for {folder}")
    for name in RUN_LOGS:
        if (folder / name).is_file():
            pack(folder / name)


@contextlib.contextmanager
def materialize(path):
    """Temporarily supply the original name to a legacy, read-only command."""
    p = Path(path)
    out = archive(p)
    if p.exists() and not out.exists():
        yield p
        return
    if not is_log(p) or out.is_symlink() or not out.is_file():
        raise ValueError(f"Missing archived log: {p}")
    # Serialize legacy users so the first reader cannot remove the second one's input.
    with out.open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if p.exists():
            yield p
            return
        meta = out.stat()
        with _temporary(p) as (tmp, staged):
            with _reader(out) as stream:
                _digest(stream, tmp)
            _seal(tmp, meta)
            os.link(staged, p)
        saved = _stamp(p.stat())
        try:
            yield p
        finally:
            if (p.exists() and _stamp(p.lstat()) == saved and out.exists()
                    and _stamp(out.lstat()) == _stamp(meta)):
                p.unlink()


def _command(args):
    command = args.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        raise ValueError("A command is required after --")
    return command


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="op", required=True)
    for name in ("pack", "verify", "cat"):
        sub = subs.add_parser(name)
        sub.add_argument("paths", type=Path, nargs="+")
    for name in ("run", "with-raw"):
        sub = subs.add_parser(name)
        sub.add_argument("--log", type=Path, action="append", required=True)
        sub.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.op == "run":
        command = _command(args)
        p = args.log[0]
        if len(args.log) != 1 or not is_log(p) or archive(p).exists():
            parser.error("run requires a single new log path")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as out:
            status = subprocess.call(command, stdout=out, stderr=subprocess.STDOUT)
        pack(p)
        return status
    if args.op == "with-raw":
        command = _command(args)
        with contextlib.ExitStack() as stack:
            for p in sorted(set(args.log)):
                stack.enter_context(materialize(p))
            return subprocess.call(command)
    for path in args.paths:
        p = path.with_suffix("") if path.suffix == ".zst" else path
        if args.op == "cat":
            with LogPath(p).open("rb") as stream:
                shutil.copyfileobj(stream, sys.stdout.buffer)
        else:
            size, sha = pack(p) if args.op == "pack" else verify(p)
            print(sha, size, p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
