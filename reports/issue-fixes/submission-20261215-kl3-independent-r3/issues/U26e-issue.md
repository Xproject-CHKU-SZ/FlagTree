# [XPU] 普通 8×1024 沿轴 0 归约被缩成 128 列，导致编译失败

> 官方独立验证通过。普通与 TLE 按轴归约 138/138，另有 6 项缓存编译检查。 [逐 PR 回执](../evidence/pr-verification/U26e/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`TileAnalysis.cpp`　沿轴 0 归约时，编译器连同输出列一起折叠。

**影响**　8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

**修复建议**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**对照结果**　普通归约 6/48 → 48/48。含 TLE 和缓存检查共 144/144。

覆盖普通归约、TLE 和缓存检查，嵌套 Welford 还需单独复核。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

**验证依据**　[U26e](../evidence/U26e.json)　·　[分项记录](../results.csv)

</details>
