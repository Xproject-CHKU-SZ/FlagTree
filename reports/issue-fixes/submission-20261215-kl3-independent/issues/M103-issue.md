# [XPU] Welford 展开后的常量形状不一致

> 问题与修订分开处理。关联 PR 待复核。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**错误定位**　`UnrollControl.cpp`　循环展开缩小使用者后仍复用原宽度的常量。

**影响**　16×32 的 Welford 在编译期类型检查失败。

**修复建议**　按实际使用片段重建常量，保留原值供未切片的使用者读取。

**对照结果**　带条件的归约与共享索引编译 0/12 → 12/12。

带孔掩码与块宽 256 还会触发跨分支引用错误。只同步常量属性时，专项仍为 15/18，合并分支与循环处理后通过 18/18。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查及 P800 组合回归

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_guarded_reductions.py
```

另在 D05 组合解压 `empty-cores-repro.zip` 复核分支与空核。

```bash
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

**验证依据**　[M103](../evidence/M103.json)　·　[分项记录](../results.csv)

</details>
