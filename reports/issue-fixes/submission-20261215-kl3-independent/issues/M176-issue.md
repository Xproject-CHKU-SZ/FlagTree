# [XPU] 跨核同步事件编号超限

> 问题与修订分开处理。关联 PR 待复核。本次 34/36，BF16 行契约 3×1 和 3×16 失败。旧 affine 30/45，位码不匹配。修正后须复测行缓冲、事件与整数 DMA。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/sdnn/receipt.json)

**错误定位**　`SDNNRowContracts.cpp`　分块仿射归一化的事件编号超出可用范围。

**影响**　事件达到 64 时可能写回错误的归一化结果。

**修复建议**　仅移除可证明冗余的前向等待，保留初始和反馈事件，约束实际事件编号。

**对照结果**　行布局编译为原版 10/24、仅更新位码 22/24、独立行修订 22/24，与 #1643 合用 24/24。仿射行测试独立版 27/27、合用版 27/27。

同文件另含 cluster 空核测试，合用版为 3/18，由独立的多结果归约修订 M175 处理。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

解压 `sdnn-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
```

**验证依据**　[M176](../evidence/M176.json)　·　[分项记录](../results.csv)

</details>
