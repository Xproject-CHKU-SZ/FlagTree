# [BACKEND] Bound XPU kernel entry names before ELF conversion

**修改**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**原因与影响**　`compiler.py · triton_xpu.cc`　编译缓存和 ELF 转换直接以完整内核名命名文件。文件名超过系统长度限制，编译或发射失败。

**历史对照**　编译与发射 1/3 → 3/3，每个内核的 128 个输出均正确。

与 #1643 都修改 triton_xpu.cc。组合测试先应用 #1643。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `M09.patch`。源码树为 `09285a89a95a37a2996a2179355a5465f697762e`。

长度 12、228、287 的入口均加载并发射，输出差异 0。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

</details>
