**运行变慢，负零变成正零。**

**定位**　倒数表达式的双精度常量触发软件除法，零输入没有单独处理（`trigonometric.xpu`）。

**修复建议**　改用 FP32 常量，零输入保留原位型。

**对照结果**　中位耗时 319.79 → 278.54 µs。最大绝对误差从 3.03×10⁻⁷ 增至 4.49×10⁻⁷，仍低于 6×10⁻⁷。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M139-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_scalar_erf.py
```

配对计时可用 `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`，前两个参数分别传入原版和候选版的设备库路径。

</details>
