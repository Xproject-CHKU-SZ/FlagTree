# [XPU] 三维 Softmax 单元素索引形状冲突

> 问题与修订分开处理。关联 PR 待复核。同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/loops/receipt.json)

**错误定位**　`Legalize.cpp`　退化维度的单元素范围在广播后保留了错误形状。

**影响**　三维 bias、mask 和 Softmax 的索引相加出现类型冲突。

**修复建议**　在合法化时等价折叠单元素范围，按目标秩重建索引。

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

**验证依据**　[M31](../evidence/M31.json)　·　[分项记录](../results.csv)

</details>
