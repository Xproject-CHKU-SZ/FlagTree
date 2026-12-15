# [XPU] 三维 ExpandDims 保留整宽来源

> 问题与修订分开处理。关联 PR 待复核。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**错误定位**　`UnrollControl.cpp`　展开后继续沿用切片前的来源维度和布局。

**影响**　三维索引升维、广播发生形状冲突。

**修复建议**　按实际插入轴和切片后的形状重建升维与关联布局。

**对照结果**　三维单轴索引编译 0/12 → 12/12。

同组用例会同时触及多处变换，按组统计。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py
```

**验证依据**　[M141](../evidence/M141.json)　·　[分项记录](../results.csv)

</details>
