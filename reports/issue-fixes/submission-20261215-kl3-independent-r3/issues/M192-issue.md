# [XPU] 历史 FP16 标量 tanh 路径触发未对齐错误

> 关联 PR 通过。可单独应用，raw 需配套 M194。 M194 单用能链接，数值 0/3。 补齐数学重载和 tanh 实现。单用离线 6/6、常规 tanh 8/8，raw 0/3 停在链接。 M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 [R3 回执](../evidence/dependencies/claims/M174/receipt.json)

**错误定位**　`libdevice.py`　KL3 原生 htanh 的隐式转换路径触发设备错误 716。

**影响**　历史环境的半精度 tanh 调用失败。当前对原故障路径仅做离线编译。

**修复建议**　显式扩为 FP32，调用修正后的 tanhf，再在算子边界回转。

**对照结果**　数学重载离线编译 3/6 → 6/6。独立补丁的饱和、低精度 tanh 8/8，与目标链接修订合用的 raw 用例 3/3。

原 FP16 标量路径只做离线编译。向量 raw 的数值依赖同目标设备库。若已有 tanh 饱和修复，只能选适配增量。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>复现步骤</summary>

解压 `M174-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_math_overloads.py
# 仅在候选数学库构建上运行
python3 -m pytest -q test_kl3_tanh_saturation.py
# 另叠加按目标链接的修订
python3 -m pytest -q test_raw_target_tanh.py
```

**验证依据**　[M192](../evidence/M192.json)　·　[分项记录](../results.csv)

</details>
