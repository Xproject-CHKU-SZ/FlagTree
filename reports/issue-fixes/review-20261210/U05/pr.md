Fixes {{OFFICIAL_ISSUE_URL_U05}}

A saturated FP32 `tanh` can return NaN, and a tiny negative input can lose its value or sign. Handle those inputs before using the exponential formulas on KL3. [Upstream implementation](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/device/trigonometric.xpu#L1211)

## Change

- Return the input bits for `|x| ≤ 2^-12`, including signed zeros and subnormals.
- Return signed one for saturated scalar operands with `|x| ≥ 16`, including infinities. NaNs continue through the floating-point path.
- Use a fifth-degree odd Taylor polynomial for vector lanes where `2^-12 < |x| ≤ 1/16`. The exponential formula handles the remaining lanes.

```mermaid
flowchart TD
    A["Scalar tanh"] --> B["Return x for tiny operands and signed one for saturated operands"]
    C["Vector tanh"] --> D["Preserve tiny input bits and evaluate an odd polynomial near zero"]
    B --> E["Regular and TLE kernels, each in default and forced-scalar mode"]
    D --> E
    E --> F["All four expanded numerical and bitwise regressions pass"]
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Original strict suite, four paths | 1/4 passed | 4/4 passed |
| Expanded suite, four paths | 0/4 passed | 4/4 passed |

Only cluster bitcode differed between builds. Each regular/TLE × default/forced-scalar route checked 91,136 identical FP32 inputs against CPU FP64 tanh rounded to FP32, with `rtol=2e-6` and `atol=1e-7`. Each route also checked 10,415 tiny outputs bitwise and 28,648 saturated outputs exactly, and compared NaNs by class. All mismatch counts were zero with the patch. The expanded corpus includes FP32 subnormals and neighbors of each branch threshold.

![P800 results for the official and patched builds](U05-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U05-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_kl3_tanh_saturation.py
```
