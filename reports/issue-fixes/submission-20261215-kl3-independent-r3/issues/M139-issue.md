# [KL3] 标量 FP32 erf 使用软件双精度除法，增加 GELU 等调用的开销

> 官方独立验证通过。标量 erf 逐点和符号位通过。配对 20 轮，中位 298.968 → 257.145 µs，候选对 CPU FP64 最大绝对差 4.49e−7。 [逐 PR 回执](../evidence/pr-verification/M139/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`trigonometric.xpu`　倒数表达式的双精度常量触发软件除法，零输入没有单独处理。

**影响**　运行变慢，负零变成正零。

**修复建议**　改用 FP32 常量，零输入保留原位型。

**对照结果**　同进程交替测量 20 轮，标量 erf 中位耗时 317.28 → 275.53 µs。相对 CPU FP64 的最大绝对误差 3.03e-07 → 4.49e-07。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 19 项组合回归，另在同一进程切换两版设备库计时

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M139-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_scalar_erf.py
```

配对计时可用 `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`，前两个参数分别传入原版和候选版的设备库路径。

**验证依据**　[M139](../evidence/M139.json)　·　[分项记录](../results.csv)

</details>
