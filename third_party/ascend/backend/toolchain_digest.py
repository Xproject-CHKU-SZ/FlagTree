"""Reuse complete toolchain SHA256 digests in a private local cache."""

import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import time

if os.name == "posix":
    import fcntl

_LOCK_WAIT_SECONDS = 5


def _json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def _identity(path, info):
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"not a regular toolchain file: {path}")
    return dict(
        path=str(path),
        device=info.st_dev,
        inode=info.st_ino,
        size=info.st_size,
        mtime_ns=info.st_mtime_ns,
        ctime_ns=info.st_ctime_ns,
        mode=info.st_mode,
        uid=info.st_uid,
        gid=info.st_gid,
    )


def _stable(path, stream, identity):
    try:
        return (_identity(path, os.fstat(stream.fileno())) == identity and _identity(path, path.lstat()) == identity)
    except (OSError, ValueError):
        return False


def _full_digest(stream):
    digest = hashlib.sha256()
    count = 0
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
        count += len(block)
    return digest.hexdigest(), count


def _open_cache(directory):
    if os.name != "posix" or not directory:
        return None
    try:
        path = Path(directory)
        if not path.is_absolute() or path.resolve(strict=True) != path:
            return None
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            info = os.fstat(fd)
            if info.st_uid == os.geteuid() and not (info.st_mode & 0o077):
                result, fd = fd, None
                return result
        finally:
            if fd is not None:
                os.close(fd)
    except (OSError, RuntimeError, ValueError):
        pass
    return None


def _private_file(info):
    return (stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid() and info.st_nlink == 1
            and not (info.st_mode & 0o022))


def _read_record(cache_fd, name, identity):
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=cache_fd)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not _private_file(info) or info.st_size > 4096:
                return None
            data = stream.read(4097)
        if len(data) > 4096:
            return None
        record = json.loads(data)
        if not isinstance(record, dict):
            return None
        checksum = record.pop("checksum", None)
        digest = record.get("digest")
        if (set(record) == {"schema", "identity", "digest"} and type(record["schema"]) is int and record["schema"] == 1
                and record["identity"] == identity and isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest)
                and checksum == hashlib.sha256(_json_bytes(record)).hexdigest()):
            return digest
    except (OSError, ValueError, RecursionError):
        pass
    return None


def _publish(cache_fd, name, identity, digest):
    record = dict(schema=1, identity=identity, digest=digest)
    record["checksum"] = hashlib.sha256(_json_bytes(record)).hexdigest()
    temporary = ".tmp-" + secrets.token_hex(12)
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=cache_fd)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(_json_bytes(record))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, name, src_dir_fd=cache_fd, dst_dir_fd=cache_fd)
    except BaseException:
        try:
            os.unlink(temporary, dir_fd=cache_fd)
        except OSError:
            pass
        raise


def _acquire_lock(cache_fd, name):
    # Keep the lock file linked. Unlinking it can split waiters across two inodes.
    fd = os.open(name + ".lock", os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=cache_fd)
    try:
        if not _private_file(os.fstat(fd)):
            raise OSError("untrusted toolchain digest lock")
        deadline = time.monotonic() + _LOCK_WAIT_SECONDS
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            except BlockingIOError:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("toolchain digest lock timed out") from None
                time.sleep(min(0.01, remaining))
    except BaseException:
        os.close(fd)
        raise


def _digest_if_complete(stream, identity):
    digest, count = _full_digest(stream)
    return digest if count == identity["size"] else None


def _digest_for_identity(path, stream, identity, cache_fd):
    if cache_fd is None:
        return _digest_if_complete(stream, identity)
    name = hashlib.sha256(_json_bytes(identity)).hexdigest() + ".json"
    digest = _read_record(cache_fd, name, identity)
    if digest is not None:
        return digest
    try:
        lock_fd = _acquire_lock(cache_fd, name)
    except OSError:
        # A slow or unavailable cache must not prevent compilation.
        return _digest_if_complete(stream, identity)
    try:
        if not _stable(path, stream, identity):
            return None
        digest = _read_record(cache_fd, name, identity)
        if digest is not None:
            return digest
        digest = _digest_if_complete(stream, identity)
        if digest is None or not _stable(path, stream, identity):
            return None
        try:
            _publish(cache_fd, name, identity, digest)
        except OSError:
            pass
        return digest
    finally:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
        except OSError:
            pass
        finally:
            os.close(lock_fd)


def file_sha256(path, cache_directory=None):
    """Return the full digest, reusing it only for the same stable file identity."""
    cache_fd = _open_cache(cache_directory)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    try:
        for _ in range(3):
            resolved = Path(path).resolve(strict=True)
            with os.fdopen(os.open(resolved, flags), "rb") as stream:
                identity = _identity(resolved, os.fstat(stream.fileno()))
                digest = _digest_for_identity(resolved, stream, identity, cache_fd)
                if digest is not None and _stable(resolved, stream, identity):
                    return digest
    finally:
        if cache_fd is not None:
            os.close(cache_fd)
    raise RuntimeError(f"toolchain file changed during hashing: {path}")
