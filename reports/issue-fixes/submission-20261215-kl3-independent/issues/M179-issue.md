# [XPU] 同核不同引擎缺少统计完成依赖

> 问题与修订分开处理。关联 PR 待复核。本次 34/36，BF16 行契约 3×1 和 3×16 失败。旧 affine 30/45，位码不匹配。修正后须复测行缓冲、事件与整数 DMA。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/sdnn/receipt.json)

**错误定位**　`SDNNRowContracts.cpp`　同一核心的不同引擎发出操作时共用了错误的前驱。

**影响**　FP16 掩码行统计重复运行偶发整行错值。

**修复建议**　按基本块、核心和引擎追踪前驱，为跨引擎依赖保留同步。

**对照结果**　同核依赖检查 12/12，适配 #1643 后为 12/12。

原版没有等价的行处理接口，接口缺失不计数值失败。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

解压 `sdnn-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_event_order.py
```

**验证依据**　[M179](../evidence/M179.json)　·　[分项记录](../results.csv)

</details>
