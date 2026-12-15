Fixes #1642

A BF16 round trip can skip rounding. Cluster stores break ties using discarded bit 0, and the fast path can turn NaN into infinity. SDNN can truncate a value before it is rounded.

**Fix**
- [Cluster stores](https://github.com/f-zhaoweiming/FlagTree/blob/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L1663-L1674) use retained bit 16 for ties and quiet NaNs before narrowing. [Paired stores](https://github.com/f-zhaoweiming/FlagTree/blob/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L1785-L1798) also preserve NaN classification.
- [KL3 SDNN](https://github.com/f-zhaoweiming/FlagTree/blob/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf/third_party/xpu/lib/Dialect/TritonXPU/Transforms/SDNNRounding.cpp#L47-L80) rounds before the truncating DMA and preserves the rounding point when a BF16 load has both narrow and wide users. [Skip the legacy name filter](https://github.com/f-zhaoweiming/FlagTree/blob/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf/third_party/xpu/backend/compiler.py#L462-L466) that erased conversion kernels containing `conv`.

**Local checks** · 59/59 passed. All 9 cluster cases also passed with `TRITONXPU_BF16_FAST=1`. Finite results and signed zeros were compared bitwise. NaNs were checked by classification.

<details>
<summary>Reproduce · P800 (KL3)</summary>

Tested [main 6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) → [PR 725fa477f](https://github.com/flagos-ai/FlagTree/pull/1643/commits/725fa477f915c4fe9fc82a8cdea800d2b28a6fdf). Rebuild the XPU extension and Python backend together. Select an idle P800 for device tests.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
unset TRITONXPU_BF16_FAST
python -m pytest -q third_party/xpu/python/test/unit/backends/test_sdnn_kernel_names.py \
  third_party/xpu/python/test/unit/language/test_kl3_bf16_rounding.py \
  third_party/xpu/python/test/unit/language/test_kl3_store_precision.py \
  third_party/xpu/python/test/unit/language/test_sdnn_shared_bf16.py
TRITONXPU_BF16_FAST=1 TRITON_CACHE_DIR="$(mktemp -d)" python -m pytest -q \
  third_party/xpu/python/test/unit/language/test_kl3_bf16_rounding.py
```
</details>
