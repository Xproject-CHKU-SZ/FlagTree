Fixes {{OFFICIAL_ISSUE_URL_D03}}

Reusing a kernel with the same launch dimensions should reuse its compiled binary, even if the caller creates a new grid callback each time.

## Change

Resolve the callable grid once after binding the arguments and use the resulting dimensions for compilation and launch. Callable grids bypass the launcher cache so a cached launcher cannot retain the closure.

```mermaid
flowchart TD
    A["Callable identity enters the key"]
    B["Bind arguments and resolve the grid once"]
    C["All eight warmups reuse one entry"]
    D["Distinct dimensions still specialize; callbacks can be collected."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| 8 warmups, cache entries | 1, 1, 1, 1, 2, 3, 4, 5 | 1, 1, 1, 1, 1, 1, 1, 1 |
| Additional cache regressions | — | 6 passed |

The same FP32 add-one kernel was warmed up four times with a tuple and four times with distinct callbacks returning that tuple. The test retained callback references to prevent reuse of Python object addresses. The launch check also passed. The six additional regressions cover list and tuple returns, dimension changes, static/dynamic cache sharing, autotune and closure collection.

![P800 results for the official and patched builds](D03-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](D03-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
python -m pytest -q test_xpu_callable_grid_cache.py
```
