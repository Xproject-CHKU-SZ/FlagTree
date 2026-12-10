Fixes {{OFFICIAL_ISSUE_URL_U24}}

A SiLU kernel that calls public FP32 `libdevice.exp2` on P800 uses a slow software double-precision path for common inputs. The device function also returns zero on positive overflow.

## Change

For common inputs, reduce `x` to an integer exponent and a residual of magnitude at most 0.5. Evaluate a degree-eight FP32 polynomial with fused multiply-add and scale by an exactly representable power of two. Return positive infinity for inputs at or above 128. Use the table path near underflow and the upper transition. The change is guarded by `__arch_xpu3__`.

```mermaid
flowchart LR
    A["Public FP32 exp2"] --> B["Split normal input into k and r"]
    B --> C["Compute 2^r with FP32 FMA and scale by 2^k"]
    A --> D["Handle positive overflow and preserve underflow path"]
    C --> E["SiLU median: 15.582 to 0.797 ms"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| SiLU median, 20 paired rounds | 15.582 ms | 0.797 ms |
| Maximum absolute error vs P800 eager SiLU | 4.7684e-7 | 4.7684e-7 |
| exp2 classification mismatches / 589,848 | 9,218 | 0 |
| Maximum finite FP32 ULP distance | 1 | 1 |

On one P800, the same process and stream alternated the official and patched cluster libraries for 20 paired runs of the same 4,194,304-element FP32 SiLU kernel. Every pair improved. The separate 589,848-input exp2 corpus compares against CPU FP64 rounded to FP32, including NaN/infinity classification and the two transition regions. The attachment includes the individual device-event samples, binary hashes and `test_silu_same_process.py` for independently built bitcodes.

![P800 results for the official and patched builds](U24-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](upstream/U24-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_public_exp2.py
```

For paired timing, set `FLAG_FILL_BASE_BC` and `FLAG_FILL_CANDIDATE_BC` to the two independently built cluster bitcodes. Set `FLAG_FILL_RESULT` to a new result JSON path.

```bash
python -m pytest -q test_silu_same_process.py
```
