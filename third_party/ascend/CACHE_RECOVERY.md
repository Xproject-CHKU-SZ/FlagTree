# Ascend kernel artifact recovery

Set `TRITON_ASCEND_CACHE_INTEGRITY=1` before starting a process with the
Ascend compiler and a private local `TRITON_CACHE_DIR`. Leave it unset to
use the ordinary cache. Custom and remote managers keep their own protocols.
This setting is independent of [toolchain fingerprinting](TOOLCHAIN_DIGEST.md).

The first lookup in verified mode builds a separate generation. Subsequent
disk lookups check the index, key, target and SHA-256 of each published file,
including the metadata and executable. The loader consumes the verified
bytes. A missing or damaged group triggers a fresh lookup under a per-key
file lock and at most one compilation in that call. Forced compilation
still bypasses hits. Errors during compilation or publication propagate.

A writer stages files in a fresh directory, checks them against compiler
output and constructs the kernel before atomically replacing the index.
Older generations remain readable. Use a local filesystem with POSIX flock
and atomic rename. Clean up old or interrupted generations only while the
cache is offline. Verified reads and retained generations cost I/O and space.

Use only trusted caches. Checksums detect accidental changes. They do not
authenticate a writer. In-memory JIT hits bypass disk lookup. Device loading,
launch failures and output differences never trigger a retry here.

Run `python -m unittest discover -s third_party/ascend/unittest/pytest_ut -p test_artifact_cache.py`
with the Ascend backend installed. These tests use only temporary files.
