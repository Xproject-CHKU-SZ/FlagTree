**修改**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**原因**　沿轴 0 归约时，编译器连同输出列一起折叠（`TileAnalysis.cpp`）。8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

合并 U26f、U26g 的测试范围。嵌套 Welford 另查。

**验证**　普通归约 6/48 → 48/48。含 TLE 和缓存检查共 144/144。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

</details>
