# [BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores

> PR 待复核，暂缓提交。suite3 离线编译或 IR 2/2。缺可采信完整套件。待 BF16 舍入和 NaN 数值回归。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/F24/receipt.json)

关联 #1642。

**修改**　以保留的第 16 位就近取偶，单独处理 NaN，保留共享计算的舍入点。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　默认路径用丢弃位判断中点，快速写回可能丢失 NaN 尾数。中点舍入方向错误，NaN 变成无穷后会漏过 isnan 检查。

**原稿验证记录**　写回 1/9 → 9/9。含共享计算共 59 项回归通过。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

使用支持 XPU 的构建。解压 `F24-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_bf16_rounding.py test_kl3_store_precision.py test_sdnn_kernel_names.py test_sdnn_shared_bf16.py
```

**验证依据**　[F24](../evidence/F24.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `F24.patch`。

[应用清单](../series/F24.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`

仅更新已有 PR #1643。

</details>
