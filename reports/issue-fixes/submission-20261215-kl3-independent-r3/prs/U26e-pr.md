# [BACKEND] Preserve output columns in ordinary and TLE KL3 reductions

> 官方独立验证通过。普通与 TLE 按轴归约 138/138，另有 6 项缓存编译检查。 [逐 PR 回执](../evidence/pr-verification/U26e/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**原因与影响**　`TileAnalysis.cpp`　沿轴 0 归约时，编译器连同输出列一起折叠。8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

**历史对照**　普通归约 6/48 → 48/48。含 TLE 和缓存检查共 144/144。

覆盖普通归约、TLE 和缓存检查，嵌套 Welford 还需单独复核。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

**验证依据**　[U26e](../evidence/U26e.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U26e.patch`。

[应用清单](../series/U26e.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U26e.patch](../patches/U26e.patch) SHA-256 `659415352a6f08aa39f19a571fecb5ea07c5fe91a8d9e6170ebe2787a43bf9cd`

</details>
