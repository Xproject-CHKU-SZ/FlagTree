Fixes {{OFFICIAL_ISSUE_URL_U20}}

The LayerNorm tutorial can lose accuracy when all values in a row share a large offset. With the identity affine transform, 191 of 524,288 outputs exceeded tolerance against the same-input CPU FP64 reference.

## Change

Subtract the first element of each row before summing. Compute the mean, variance and normalized output in those centered coordinates, then add the origin back when storing the row mean.

```mermaid
flowchart TD
    A["Direct FP32 summation loses small variations"]
    B["Center the row before all three forward calculations"]
    C["191 out-of-tolerance outputs become zero"]
    D["Measurements cover the tutorial forward kernel on the stated inputs."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10 and PyTorch 2.9.0+cu129, with the XPU Release build, host LLVM 22.1.8 and XTDK LLVM 19. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| Identity affine, outputs outside tolerance | 191 / 524,288 | 0 / 524,288 |
| Random affine, outputs outside tolerance | 0 | 0 |

Use the same 512 × 1,024 FP32 input, epsilon 0.001 and affine parameters for both formulas. Compare against CPU FP64 with `atol = rtol = 3e-4`. The random-affine control passed both formulas. Validation covers the tutorial forward operation. Set `FLAGTREE_SRC` to the source checkout under test before extracting its forward kernel.

![P800 results for the official and patched builds](U20-results.png)

The figure summarizes the recorded test output. The attachment includes the source extracts and their SHA-256 hashes.

Extract the reproducer into an empty directory on a P800 with the build under test installed. Use a fresh cache for each build. [Reproducer and results](U20-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```
