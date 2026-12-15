# [XPU] 去掉单元素维度后无法推导布局

> 官方独立验证通过。沿用同树循环 21/21、池化 16/16，新增无 reshape 池化 16/16。 [逐 PR 回执](../evidence/pr-verification/loops/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`TritonToTritonXPUPass.cpp`　共享行号或布尔掩码被直接 reshape，原布局仍被另一使用点依赖。

**影响**　二维加载与一维写回并存时编译失败。

**修复建议**　只在目标使用点重建去掉单维的索引，不改变其他使用者。

**对照结果**　原版 reshape 变体编译失败 16/16。循环与索引修订后，短输入实卡 8/8，长输入只生成二进制 8/8。无 reshape 的原版对照分别为 8/8 和 8/8。

短序列发射设备内核，长序列只编译。该测试只覆盖生成的双归约。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 编译与双归约缩减对照

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_pool.py
python3 -m pytest -q test_pool_without_reshape.py
```

**验证依据**　[M169](../evidence/M169.json)　·　[分项记录](../results.csv)

</details>
