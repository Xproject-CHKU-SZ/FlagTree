# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

> PR 待复核，暂缓提交。离线探针 2/2。缺可采信完整套件。待 FP32 exp2 的底数、宽块和边界回归。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/F17/receipt.json)

关联 #1248，仅处理 exp2 的底数问题。

**修改**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**原因与影响**　`LegalizeExternEW.cpp`　cluster 路径把 FP32 的 exp2 编译成自然指数。输入 3 得到 20.085537，正确值是 8。

**原稿验证记录**　输入 [1, 3] 改动后得到 [2, 8]。块长 256、8192 的回归从 0/2 变为 2/2。

解包失败仍需单独核查。已有 #1643 时使用兼容增量。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
python3 -m pytest -q test_xpu_exp2.py
```

**验证依据**　[F17](../evidence/F17.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `F17.patch`。

[应用清单](../series/F17.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [F17.patch](../patches/F17.patch) SHA-256 `31966f3423a704151fe1143daf54bd03686c4df1e4587191e4d1fece73959d96`

</details>
