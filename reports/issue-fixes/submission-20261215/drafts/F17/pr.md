The cluster path returns 20.085537 for `tl.math.exp2(3.0)` because it lowers the operation to a natural exponential. Rewrite FP32 tensor `math.exp2(x)` as `math.exp(x * ln(2))` in external elementwise legalization.

## P800 validation

Tested on KL3 with the XPU Release build at [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) and the corresponding patch. The result is 8.0 at block sizes 256 and 8192. Both sizes compiled on the baseline. This addresses the numerical part of #1248. The historical `triton_xpu.unpack` failure needs separate verification. SDNN tables and the public device-library implementation are outside this change.

Unpack `F17-repro.zip` in a clean directory with the build under test installed.

```bash
TRITON_CACHE_DIR="$(mktemp -d)" python reproduce.py
```
