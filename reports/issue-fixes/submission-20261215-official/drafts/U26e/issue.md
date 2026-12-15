### 问题定位
沿轴 0 归约时，编译器错误折叠了应保留的列。

### 错误后果
8×1024 输入的 1024 个列和被压成 128 个槽，布局校验失败。

### 如何解决
建议只折叠归约轴，按每核实际槽位分配缓存，对齐 DMA 与索引布局。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 设备回归和主机编译检查。普通归约通过数 6/48 → 48/48。原例 131,072 个列和全对，输入与哨兵完好。含 TLE 和缓存检查共 144/144。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26e-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

</details>
