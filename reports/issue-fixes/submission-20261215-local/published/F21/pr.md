Related to #1458

The prebuilt SDNN pass drops `% PERIOD` from some rank-1 loads. Once the index wraps, a valid store can receive padding from beyond the logical input.

**Fix** · [Capture the period](https://github.com/f-zhaoweiming/FlagTree/blob/8a78ee595490073cf48092a443c641b0a8d03d3b/third_party/xpu/lib/Dialect/TritonXPU/Transforms/Rank1Wrap.cpp#L78) before conversion. After fusion, [split each DMA at the next wrap](https://github.com/f-zhaoweiming/FlagTree/blob/8a78ee595490073cf48092a443c641b0a8d03d3b/third_party/xpu/lib/Dialect/TritonXPU/Transforms/Rank1Wrap.cpp#L304-L315). Keep read and store masks independent. For BF16 → FP32, [split the unaligned prefix](https://github.com/f-zhaoweiming/FlagTree/blob/8a78ee595490073cf48092a443c641b0a8d03d3b/third_party/xpu/lib/Dialect/TritonXPU/Transforms/Rank1Wrap.cpp#L338-L362) at the next 32-lane SRAM row.

This covers direct, unit-stride KL3 SDNN loads with a positive constant period. Reject ambiguous DMA matches. Recheck the workaround when the vendor objects change.

**Local checks** · 231/231 passed, including 54 widening cases. The unmasked period-7 probe in the combined build wrote all 19 expected values and preserved the input and tail guard.

<details>
<summary>Reproduce · P800 (KL3)</summary>

Tested [main 6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) → [PR 8a78ee595](https://github.com/flagos-ai/FlagTree/pull/1465/commits/8a78ee595490073cf48092a443c641b0a8d03d3b). Rebuild the XPU extension and Python backend together. Select an idle P800 for device tests.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q third_party/xpu/python/test/unit/backends/test_rank1_wrap_lowering.py \
  third_party/xpu/python/test/unit/language/test_rank1_wrap.py \
  third_party/xpu/python/test/unit/language/test_xpu_wrapped_widen.py
```
</details>
