# [BACKEND] Preserve output columns in ordinary and TLE KL3 reductions

**修改**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**原因与影响**　`TileAnalysis.cpp`　沿轴 0 归约时，编译器连同输出列一起折叠。8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

**历史对照**　普通归约 6/48 → 48/48。含 TLE 和缓存检查共 144/144。

覆盖普通归约、TLE 和缓存检查，嵌套 Welford 还需单独复核。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U26e.patch`。源码树为 `143f9c8e1802c2301a5852f1802bd82f5d2ac8ec`。

普通与 TLE 按轴归约 138/138，另有 6 项缓存编译检查。

若后续修正带掩码的私有 LM 写入，请复用本改动提供的 64 字节对齐。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

</details>
