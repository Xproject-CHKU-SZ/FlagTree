# [XPU] TLE raw 晚链接混入两套目标库

> 关联 PR 通过。可单独应用，raw 需配套 M174。 M174 常规 tanh 8/8，单用 raw 0/3，LLVM 19 读入 LLVM 22 的 xpu3s 位码失败。 按当前目标筛选链接库，单用三种精度均执行，数值 0/3。 M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 [R3 回执](../evidence/dependencies/claims/M194/receipt.json)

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
