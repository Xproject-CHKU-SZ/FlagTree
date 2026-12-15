# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

**修改**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**原因与影响**　`trigonometric.xpu`　指数商在饱和区溢出，在零附近相减又损失精度。大输入可能返回 NaN，极小值和负零可能丢失。

**历史对照**　普通与 TLE 的标量、向量用例 0/4 → 4/4。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U05.patch`。源码树为 `6806d306513729300e50207277b96ecc1794fd0b`。

独立 tanh 饱和、非有限值和符号零回归 4/4。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_tanh_saturation.py
```

</details>
