Fixes #1645

KL3 extracts each FP32 lane before scalar `exp.f.rn`. In a 2048 × 2048 Add + Softmax kernel, this change cuts static lane extracts from 1,138 to 2 and median time from 186.64 to 115.66 µs.

**Fix** · [Keep natural exp explicit](https://github.com/f-zhaoweiming/FlagTree/blob/3fb6727d59432937ecb95cca524222db3b4947e6/third_party/xpu/lib/Conversion/TritonXPUToLLVM/VectorizedOpToLLVM.cpp#L336-L345) for KL3 `v16f32`. [Group independent calls](https://github.com/f-zhaoweiming/FlagTree/blob/3fb6727d59432937ecb95cca524222db3b4947e6/third_party/xpu/lib/Target/LLVMXPU/GroupedExp/KL3GroupedExp.cpp#L105-L135) and move each vector through core-private local memory. Retain all scalar exponentials and [reuse ordered comparison masks](https://github.com/f-zhaoweiming/FlagTree/blob/3fb6727d59432937ecb95cca524222db3b4947e6/third_party/xpu/lib/Target/LLVMXPU/GroupedExp/KL3GroupedExp.cpp#L72-L91) for matching selects.

**Local checks** · Both KL3 kernels passed with zero lane extracts and 32 or 1,024 scalar exponentials. LLVM 19 and 22 passed FileCheck for KL3 and KL2. Hardware tests covered KL3 only.

Both builds passed five numerical checks. Each median uses 31 device-event samples on the same P800, with eight calls per graph replay after five warm-ups. Eager took 77.34 µs, so the fused kernel is still 49.5% slower.

<details>
<summary>Reproduce · P800 (KL3)</summary>

Tested [main 6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) → [PR 3fb6727d5](https://github.com/flagos-ai/FlagTree/pull/1646/commits/3fb6727d59432937ecb95cca524222db3b4947e6). Rebuild the XPU extension and Python backend together. Select an idle P800 for device tests.

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
# Point LLVM_DIR at the matching LLVM CMake package.
cmake -S third_party/xpu/lib/Target/LLVMXPU/GroupedExp -B build/grouped-exp -DLLVM_DIR="$LLVM_DIR"
cmake --build build/grouped-exp --target check-kl3-grouped-exp
python -m pytest -q third_party/xpu/python/test/unit/language/test_grouped_exp.py
```
</details>
