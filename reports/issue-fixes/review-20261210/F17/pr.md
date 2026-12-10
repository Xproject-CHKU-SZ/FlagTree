Related to #1248.

On P800, `tl.math.exp2(3.0)` returns 20.085537 because the cluster lowering reaches a natural-exponential instruction. Rewrite FP32 `math.exp2(x)` as `math.exp(x * ln(2))` so the tested input returns 8.0.

## Change

Add the rewrite to the cluster external-elementwise legalization pass before Triton-to-XPU conversion. Build the FP32 constant with the input tensor type. This addresses the numerical result in the existing issue. Its historical `triton_xpu.unpack` compile failure remains a separate report. [Issue #1248](https://github.com/flagos-ai/FlagTree/issues/1248)

```mermaid
flowchart TD
    A["FP32 exp2 reaches natural exp on KL3"]
    B["Rewrite as exp of x multiplied by ln(2)"]
    C["exp2(3) returns 8 on the tested P800"]
    D["This change addresses the numerical part of issue 1248."]
    A --> B --> C
    C -.-> D
```

## P800 validation

December 10 verification used P800/KL3, Python 3.10, PyTorch 2.9.0+cu129 and the XPU Release build. Both block sizes compiled on the official base. [Official base 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1)

| Test | Official base | With this patch |
|---|---|---|
| exp2(3.0) | 20.085537 | 8.0 |
| FP32 regression, blocks 256 and 8192 | 0/2 passed | 2/2 passed |

The regression compares 65,536 FP32 values against CPU FP64 base-two exponential rounded to FP32. It includes positive and negative integers, ±120, infinities and NaN. Zero absolute tolerance also detects a reference value at −120 incorrectly underflowing to zero. Hardware validation covers KL3.

![P800 exp2 numerical regression](F17-results.png)

Extract the attachment into an empty directory and use the installed build under test. The image summarizes its archived output. [Reproducer and results](F17-repro.zip)

```bash
TRITON_CACHE_DIR="$(mktemp -d)" python reproduce.py
```

The patch also adds the full numerical regression. From the patched source tree, run the installed compiler against `third_party/xpu/python/test/unit/language/test_xpu_exp2.py` with pytest.
