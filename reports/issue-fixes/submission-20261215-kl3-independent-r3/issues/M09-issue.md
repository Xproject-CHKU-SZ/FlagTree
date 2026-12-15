# [XPU] 较长的内核入口名使汇编缓存和 ELF 转换报文件名过长

> 官方独立验证通过。长度 12、228、287 的入口均加载并发射，输出差异 0。 [逐 PR 回执](../evidence/pr-verification/M09/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`compiler.py · triton_xpu.cc`　编译缓存和 ELF 转换直接以完整内核名命名文件。

**影响**　文件名超过系统长度限制，编译或发射失败。

**修复建议**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**对照结果**　编译与发射 1/3 → 3/3，每个内核的 128 个输出均正确。

与 #1643 都修改 triton_xpu.cc。组合测试先应用 #1643。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[M09](../evidence/M09.json)　·　[分项记录](../results.csv)

</details>
