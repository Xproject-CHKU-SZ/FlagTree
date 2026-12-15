# [XPU] 补充 #1248 的 FP32 exp2 底数错误复现

> 问题与修订分开处理。关联 PR 待复核。待 FP32 exp2 的底数、宽块和边界回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/F17/receipt.json)

补充 #1248 的底数错误复现。

**错误定位**　`LegalizeExternEW.cpp`　cluster 路径把 FP32 的 exp2 编译成自然指数。

**影响**　输入 3 得到 20.085537，正确值是 8。

**修复建议**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**对照结果**　输入 [1, 3] 改动后得到 [2, 8]。块长 256、8192 的回归从 0/2 变为 2/2。

解包失败仍需单独核查。已有 #1643 时使用兼容增量。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
python3 -m pytest -q test_xpu_exp2.py
```

**验证依据**　[F17](../evidence/F17.json)　·　[分项记录](../results.csv)

</details>
