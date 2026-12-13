// KL3 FP32 reference excerpt from the validated centered inference kernel.
// Single-core, private, aligned LM tile. n = 64..1536, in multiples of 64.
// Destructive: on return tile contains centered values. Use tile * inv for y.
// The caller owns all loads, stores, affine arithmetic and tail handling.
#pragma once
#include "xpu/kernel/xtdk.h"
#include "xpu/kernel/xtdk_simd.h"

namespace layernorm_reference {
// Combine lanes at distances 8, 4, 2 and 1 (shift counts are in bits).
static __device__ inline float fold(float32x16_t x) {
    x = vvadd_float32x16(x, vsrlp_float32x16(256, x));
    x = vvadd_float32x16(x, vsrlp_float32x16(128, x));
    x = vvadd_float32x16(x, vsrlp_float32x16(64, x));
    x = vvadd_float32x16(x, vsrlp_float32x16(32, x));
    return vextracti_f<0>(x);
}

struct CenteredStats { float mean, inv; };
static __device__ inline CenteredStats center_fp32(float *tile, int n, float eps) {
    #pragma clang fp contract(off)
    float pivot = tile[0];
    if (!__builtin_isfinite(pivot)) pivot = 0.f;
    float32x16_t sum = {}, square = {};
    for (int k = 0; k < n; k += 16) {
        auto d = svadd_float32x16(-pivot, vload_lm_float32x16(tile + k));
        sum = vvadd_float32x16(sum, d);
        vstore_lm_float32x16(tile + k, d);
    }
    mfence_lm();
    float delta = fold(sum) / n;
    // Keep x - pivot - delta in local memory. Subtracting the rounded
    // (pivot + delta) directly from x would lose the low bits again.
    for (int k = 0; k < n; k += 16) {
        auto z = svadd_float32x16(-delta, vload_lm_float32x16(tile + k));
        square = __builtin_elementwise_fma(z, z, square);
        vstore_lm_float32x16(tile + k, z);
    }
    mfence_lm();
    return {pivot + delta, 1.f / __builtin_sqrtf(fold(square) / n + eps)};
}
}  // namespace layernorm_reference
