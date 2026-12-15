# [BACKEND] Bound XPU kernel entry names before ELF conversion

> PR 待复核，暂缓提交。离线探针 3/3。缺可采信完整套件。长入口离线生成 3/3，待实际加载和发射。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/M09/receipt.json)

**修改**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**原因与影响**　`compiler.py · triton_xpu.cc`　编译缓存和 ELF 转换直接以完整内核名命名文件。文件名超过系统长度限制，编译或发射失败。

**原稿验证记录**　编译与发射 1/3 → 3/3，每个内核的 128 个输出均正确。

与 #1643 都修改 triton_xpu.cc。组合测试先应用 #1643。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[M09](../evidence/M09.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `M09.patch`。

[应用清单](../series/M09.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [M09.patch](../patches/M09.patch) SHA-256 `8658a8c5c82af469ae5785211ffb59e96fc0193335209eade1f73b97eac332c5`

</details>
