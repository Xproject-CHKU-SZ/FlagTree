# [XPU] P800 转换 BF16 时中点舍入错误，NaN 可能变成无穷

> 问题与修订分开处理。关联 PR 待复核。待 BF16 舍入和 NaN 数值回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/F24/receipt.json)

相关修复见 #1643。

**错误定位**　`LoadStoreOpToLLVM.cpp`　默认路径用丢弃位判断中点，快速写回可能丢失 NaN 尾数。

**影响**　中点舍入方向错误，NaN 变成无穷后会漏过 isnan 检查。

**修复建议**　以保留的第 16 位就近取偶，单独处理 NaN，保留共享计算的舍入点。

**对照结果**　写回 1/9 → 9/9。含共享计算共 59 项回归通过。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

使用支持 XPU 的构建。解压 `F24-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_bf16_rounding.py test_kl3_store_precision.py test_sdnn_kernel_names.py test_sdnn_shared_bf16.py
```

**验证依据**　[F24](../evidence/F24.json)　·　[分项记录](../results.csv)

</details>
