# [XPU] SDNN 不支持同类型 INT64 搬运

> 关联 PR 待复核。U06、U29c 实卡对照通过，仿射行 27/27、整数 DMA 84/84。独立编译 34/36，BF16 3×1 与 3×16 行契约仍失败。 [逐 PR 回执](../evidence/pr-verification/sdnn/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`SDNNRowContracts.cpp`　64 位整数未被映射到可用的传输宽度。

**影响**　整数复制和加法在生成 LLVM 时失败。

**修复建议**　调度后按两个 32 位字搬运，换算长度、偏移和步长，保留原字节数。

**对照结果**　原版整数搬运进程提前退出，缺少完整回执。行修订的整数回归 84/84。匹配依赖的累计构建 P72 为 84/84。

仅在带匹配 SDNN 依赖的候选环境执行整数回归。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

解压 `sdnn-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_int_dma.py
```

**验证依据**　[M190](../evidence/M190.json)　·　[分项记录](../results.csv)

</details>
