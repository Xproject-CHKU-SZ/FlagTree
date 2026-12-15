# [XPU] TLE raw 晚链接混入两套目标库

> 关联 PR 待复核。独立 raw 三种精度均能链接，逐位数值检查 0/3。缺同树通过的数学结果，叠加 M174 的旧结果单列。 [逐 PR 回执](../evidence/pr-verification/M194/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`compiler.py`　晚链接时同时引入 Bigcore 和 SDNN 的设备库。

**影响**　不属于当前目标的符号进入最终链接。

**修复建议**　按当前目标筛选设备库，早期和晚期链接保持同一目标。

**对照结果**　TLE raw 三种精度的原版均未能链接。独立补丁后 3/3 可执行，数值检查 0/3。再叠加数学函数修订，数值通过 3/3。

本补丁修正链接库选择。完整的 tanh 数值检查同时需要低精度数学函数修订。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `M194-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_raw_target_tanh.py
```

**验证依据**　[M194](../evidence/M194.json)　·　[分项记录](../results.csv)

</details>
