# Ascend compiler identity and digest reuse

The default Ascend backend hash remains the target string. This change is
opt-in. As usual, updating Triton source files changes the Triton version key
and may cause a cold compilation after an upgrade.

Choose a mode before starting Python and keep the toolchain and settings fixed
for that process. Restart workers after an upgrade. Existing in-memory JIT
entries and memoized backend hashes are not live file watchers.

| Environment | Backend hash | Persistent digest reuse |
| --- | --- | --- |
| Both variables unset | Original target string | Off |
| `TRITON_ASCEND_TOOLCHAIN_FINGERPRINT=1` only | Target, resolved compiler path and SHA-256 | Off |
| Nonempty `TRITON_ASCEND_DIGEST_CACHE_DIR` | Same fingerprint, regardless of the other variable | Compiler and libtriton for NPU cache keys |

For example, on a trusted local Linux filesystem, run these commands once
and reuse the same directory across workers.

```sh
export TRITON_ASCEND_DIGEST_CACHE_DIR="$(mktemp -d /tmp/ascend-digest.XXXXXXXX)"
python -m unittest discover -s third_party/ascend/unittest/pytest_ut -p test_toolchain_digest.py
```

The tests need an Ascend build of Triton. They use temporary files for
compiler replacements and do not run an NPU kernel.

Use an absolute, existing directory owned by the worker with mode 0700
and no symlink components. A missing or unsuitable directory disables
persistent reuse but keeps the fingerprint. The compiler must be readable
when fingerprinting is enabled. A changed file identity, bad record or lock
timeout triggers a full read. Only a stable digest is published via atomic
replacement. Old records can be discarded when no workers use the directory.

The cache trusts the local account and filesystem metadata. The checksum
detects accidental record damage and does not authenticate a writer.
This feature does not verify compiled kernel binaries, hash all transitive
compiler dependencies, or change cache lookup for other backends.
