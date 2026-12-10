Fixes {{OFFICIAL_ISSUE_URL_M139}}

This change speeds up kernels that use scalar FP32 `erf` on KL3 and preserves the sign of zero. The compiler was emitting a software double-precision divide for a single-precision result.

## Change

Use FP32 literals for the reciprocal in scalar `erf` and return signed zero before evaluating the approximation. Add a regression covering all 65,536 FP16 input bit patterns promoted to FP32, signed zeros, infinities and NaN.

```mermaid
flowchart TD
    A["Scalar FP32 erf widens its reciprocal to FP64"]
    B["Use FP32 literals and return signed zero unchanged"]
    C["Scalar kernel 324.75 to 278.61 us, median of 20 pairs"]
    D["All 20 paired samples improved; edge and signed-zero regression passed."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Scalar-erf median, 20 paired rounds | 324.75 µs | 278.61 µs |
| Maximum absolute error vs CPU FP64 | 3.0282e-7 | 4.4880e-7 |
| Special-value and signed-zero regression | 1 failed | 1 passed |

The same scalar kernel and 65,536 operands ran in 20 alternating pairs on one P800, changing only cluster bitcode. All 20 patched samples were faster. The separate edge regression uses an absolute tolerance of 6e-7 and tests zero signs independently. Run `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json` with the two rebuilt libraries to repeat the timing.

![P800 results for the official and patched builds](M139-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](M139-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_scalar_erf.py
```
