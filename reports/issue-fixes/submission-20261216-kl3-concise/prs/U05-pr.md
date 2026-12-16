# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

**问题定位**　`trigonometric.xpu` 中，指数商在饱和区溢出，在零附近相减又损失精度。

**问题后果**　大输入可能返回 NaN，极小值和负零可能丢失。

**如何修复**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**修复的依赖关系**　可独立应用 `U05.patch`。与 M174 的 tanh 改动重叠，后续合入 M174 时需适配。

**复现包**　`U05-repro.zip`。解压后运行 `pytest -q test_kl3_tanh_saturation.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。普通及 TLE 标量、向量回归 0/4 → 4/4，覆盖饱和、非有限值和符号零。
