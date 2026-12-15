# [XPU] Welford 循环跨区域引用无效值

> 问题与修订分开处理。关联 PR 待复核。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**错误定位**　`UnrollControl.cpp`　展开循环后值映射跨越了有效支配范围。

**影响**　32×64 分块在 SSA 校验阶段被拒绝。

**修复建议**　同步映射循环初值、区域参数和结果，确保定义支配使用点。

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

**验证依据**　[M119](../evidence/M119.json)　·　[分项记录](../results.csv)

</details>
