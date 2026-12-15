# [XPU] 私有本地内存的掩码读取丢失布局与逐元素选择语义

> 问题与修订分开处理。关联 PR 待复核。待私有 LM 掩码加载、回填值和保护区。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U26b/receipt.json)

**错误定位**　`TLECoreTiling.cpp`　本地指针变换布局时，掩码和回填值仍保留旧布局。

**影响**　编译可能失败，或在无效位置返回错误值。

**修复建议**　随指针同步转换掩码和回填值，逐元素保留条件选择。

**对照结果**　掩码读取 0/13 → 13/13，原例 8 种配置均无错行。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

**验证依据**　[U26b](../evidence/U26b.json)　·　[分项记录](../results.csv)

</details>
