**大输入可能返回 NaN，极小值和负零可能丢失。**

**定位**　指数商在饱和区溢出，在零附近相减又损失精度（`trigonometric.xpu`）。

**修复建议**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**对照结果**　普通与 TLE 的标量、向量用例 0/4 → 4/4。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_kl3_tanh_saturation.py
```

</details>
