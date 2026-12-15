# [XPU] 连续归约错误复用共享累加器

> 问题与修订分开处理。关联 PR 待复核。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**错误定位**　`UnrollControl.cpp`　同一循环中均值、中心平方和和计数按不同宽度切片。

**影响**　后续 Welford 合并时参数形状不同。

**修复建议**　按实际使用点同步切分初值、循环状态和合并结果。

**对照结果**　带条件的归约与共享索引编译 0/12 → 12/12。

此为同组编译回归，未单独关闭每个变换，也未据此判定模型精度。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py
```

**验证依据**　[M140](../evidence/M140.json)　·　[分项记录](../results.csv)

</details>
