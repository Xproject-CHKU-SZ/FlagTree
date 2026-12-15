# [BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores

关联 #1642。

**修改**　以保留的第 16 位就近取偶，单独处理 NaN，保留共享计算的舍入点。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　默认路径用丢弃位判断中点，快速写回可能丢失 NaN 尾数。中点舍入方向错误，NaN 变成无穷后会漏过 isnan 检查。

**历史对照**　写回 1/9 → 9/9。含共享计算共 59 项回归通过。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `F24.patch`。源码树为 `66d09722e55ef2d78423d58f06fa805c552eadcf`。

BF16 舍入、NaN 边界、SDNN 转换及共享加载 57/57。

<details>
<summary>验证步骤</summary>

使用支持 XPU 的构建。解压 `F24-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_bf16_rounding.py test_kl3_store_precision.py test_sdnn_kernel_names.py test_sdnn_shared_bf16.py
```

</details>
