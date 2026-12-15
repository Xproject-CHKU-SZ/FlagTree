# [XPU] P800 SDNN 缺少 tt.silu 查表函数，SiLU 首次编译失败

> 官方独立验证通过。激活、查表及缓存回归 35/35。65,536 项对照最大绝对差 1.97e−5，20 次设备计时中位 21.37 µs。 [逐 PR 回执](../evidence/pr-verification/U07/receipt.json) 下文旧版和组合数据仅供对照。

相关修复见 #1652。

**错误定位**　`compiler.py · make_ewtable`　SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。

**影响**　首次编译报 KeyError，宽区间查表外推还会增大误差。

**修复建议**　注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。

**对照结果**　原版 0/2，改动后 2/2。区间 [−3, 3] 内 65,536 项均在阈值内，最大绝对误差 1.967×10⁻⁵。组合套件通过 35/35。

数值检查只覆盖所列区间。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

使用支持 XPU 的构建。解压 `U07-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_activation_precision.py test_sdnn_silu_lut.py
```

**验证依据**　[U07](../evidence/U07.json)　·　[分项记录](../results.csv)

</details>
