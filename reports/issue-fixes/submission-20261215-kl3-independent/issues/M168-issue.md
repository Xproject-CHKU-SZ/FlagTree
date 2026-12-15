# [XPU] 缓冲预算重试复用已降层模块

> 关联 PR 的独立验证范围为 suite2 离线编译或 IR 8/8，无设备项。仅验证 IR 重试、预算下限与诊断，无设备入口。 [独立回执](../evidence/pr-verification/M168/receipt.json)

**错误定位**　`compiler.py`　文件入口重试时复用上次已改写的模块，折半预算还可能越过下限。

**影响**　合法的较小预算也会编译失败。

**修复建议**　重试时从原始文本重新解析，预算最低保留 16。

**对照结果**　缓冲预算、重试与下限检查 1/8 → 8/8。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `M168-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_ir_retry.py
```

**验证依据**　[M168](../evidence/M168.json)　·　[分项记录](../results.csv)

</details>
