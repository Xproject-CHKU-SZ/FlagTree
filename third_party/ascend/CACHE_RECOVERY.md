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

## Controlled fallback

An ordinary call always propagates lowering errors. To opt in for one
synchronous inference operator, supply the actual JIT function, an Ascend
lowering stage, an exact exception type and a predicate for a known diagnostic.
Use an independent native operation with the same inputs. For example, a
caller with a validated compiler diagnostic can scope one call as follows.

```python
from triton.backends.ascend.controlled_fallback import CompileCase, run_with_fallback

case = CompileCase(kernel, "ttadapter", RuntimeError, matches_known_diagnostic)
result = run_with_fallback(
    lambda: compiled_op(x),
    case=case,
    eager=lambda: native_op(x),
    synchronize=torch.npu.synchronize,
    observe=events.append,
)
```

Omit `eager` for strict mode. The compiler records the actual lowering
exception and cause inside this call. Only the identical escaping exception
from a single compilation of that kernel can invoke the callback, once.
The predicate must return `True`. Errors in synchronization, native execution,
disk I/O, device loading or launch propagate. Returned values are never a
fallback trigger. Check outputs independently against the native reference.

For one exclusively owned module instance, use
`with route_module(module, case=case, guard=guard, eager=native, synchronize=sync):`.
The guard and native callback receive the module followed by the original
forward arguments. Validate inference mode, placement, dtype and shape in
the guard. The original binding is restored on exit. No registrations change.
Use only a pure single-kernel operation. The caller must exclude mutations,
prior launches, autotuning and asynchronous compilation. Never pass a native
callback that would re-enter the same route.

Run `python -m unittest discover -s third_party/ascend/unittest/pytest_ut -p test_controlled_fallback.py`
for strict, fallback, restoration and negative cases.
