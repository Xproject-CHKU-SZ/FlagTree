Addresses the incorrect numerical result reported in #1248. On P800, a plain Triton kernel evaluating `tl.math.exp2(3.0)` returns `20.085537`. With this change it returns `8.0`. The historical `triton_xpu.unpack` failure described in the same issue is tracked separately. [Issue #1248](https://github.com/flagos-ai/FlagTree/issues/1248)

## Implementation

The XPU cluster pipeline runs `TritonXPULegalizeExternEW` before converting Triton to the XPU dialect. The backend lowers `math.exp` through LLVM's `exp2` intrinsic to the KL3 instruction `exp.f.rn`, which computes the natural exponential. The original legalization patterns allow an explicit base-two exponential to reach that path without the change of base. [Pass registration](https://github.com/flagos-ai/FlagTree/blob/e6a8799cc14819def1bdb8fe68b018fd774fe4c9/third_party/xpu/backend/compiler.py#L495) · [Existing exponent lowering](https://github.com/flagos-ai/FlagTree/blob/e6a8799cc14819def1bdb8fe68b018fd774fe4c9/third_party/xpu/lib/Conversion/TritonXPUToLLVM/ElementwiseOpToLLVM.cpp#L192) · [Documented instruction semantics](https://github.com/flagos-ai/FlagTree/blob/e6a8799cc14819def1bdb8fe68b018fd774fe4c9/third_party/xpu/lib/Dialect/TritonXPU/Transforms/LegalizeExternEW.cpp#L11)

Add a rewrite for ranked FP32 tensor `math.exp2` operations. It emits an FP32 multiply by `ln(2)` followed by `math.exp`, using the input tensor type for the constant. This implements `2ˣ = exp(x × ln(2))` in the existing cluster pipeline.

## Regression coverage

Add a device test for blocks of 256 and 8192 elements. It checks 65536 FP32 values against a CPU FP64 base-two reference rounded to FP32, including negative and positive integers, ±120, both infinities, and NaN. The test uses zero absolute tolerance, so underflowing the reference value at −120 to zero would fail.

```bash
python -m pytest -q third_party/xpu/python/test/unit/language/test_xpu_exp2.py
```

| P800 check | Official base | With the patch |
|---|---:|---:|
| Standalone reproducer, 8192 elements | 6144 mismatches | Passed |
| Device regression, block sizes 256 and 8192 | 2 failed on values | 2 passed |

Both builds use commit `e6a8799cc`, identical XPU toolchain packages, and the same physical P800. Device validation covers KL3. The existing cluster legalization pass is shared, and this rewrite has no architecture guard; behavior on other XPU generations has not been measured. [Base commit](https://github.com/flagos-ai/FlagTree/commit/e6a8799cc14819def1bdb8fe68b018fd774fe4c9)

A later [P800 retest on #1248](https://github.com/flagos-ai/FlagTree/issues/1248#issuecomment-7009747976) observed incorrect base-two values at all five tested block sizes. All five compiled. This PR addresses the numerical part of #1248. The patch was also checked against [the December 4 main revision](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404).
