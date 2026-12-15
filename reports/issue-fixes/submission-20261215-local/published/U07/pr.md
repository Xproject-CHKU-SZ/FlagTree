Fixes #1651

Cold compilation fails because SDNN requests `tt.silu` but `make_ewtable` has no entry for it. Tables with different sample intervals can also share a cache key.

**Fix** · [Register SiLU](https://github.com/f-zhaoweiming/FlagTree/blob/bca71916c44bbf73a3b08f896e6a391c7135da9a/third_party/xpu/backend/compiler.py#L645) and [key tables by interval](https://github.com/f-zhaoweiming/FlagTree/blob/bca71916c44bbf73a3b08f896e6a391c7135da9a/third_party/xpu/backend/compiler.py#L683-L686). For KL3 SDNN FP32, [compute x × sigmoid(x)](https://github.com/f-zhaoweiming/FlagTree/blob/bca71916c44bbf73a3b08f896e6a391c7135da9a/third_party/xpu/lib/Dialect/TritonXPU/Transforms/SDNNActivation.cpp#L67-L74) to avoid extrapolating the SiLU table. Preserve signed zero when the kernel also stores `-x`.

**Local checks** · 35/35 tests passed, including a [direct table and cache test](https://github.com/f-zhaoweiming/FlagTree/blob/bca71916c44bbf73a3b08f896e6a391c7135da9a/third_party/xpu/python/test/unit/language/test_sdnn_silu_lut.py#L30). All 18 offline cases generated the expected table. In the combined build, the maximum absolute error against device eager was 1.967e−5 over 65,536 FP32 inputs in [−40, 40]. No error exceeded 3e−4.

<details>
<summary>Reproduce · P800 (KL3)</summary>

Tested [main 6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) → [PR bca71916c](https://github.com/flagos-ai/FlagTree/pull/1652/commits/bca71916c44bbf73a3b08f896e6a391c7135da9a). Rebuild the XPU extension and Python backend together. Select an idle P800 for device tests.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q third_party/xpu/python/test/unit/language/test_sdnn_silu_lut.py \
  third_party/xpu/python/test/unit/language/test_sdnn_activation_precision.py
```
</details>
