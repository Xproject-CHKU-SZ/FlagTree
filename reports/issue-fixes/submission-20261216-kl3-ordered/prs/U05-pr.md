# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

**问题定位**　`trigonometric.xpu` 中，指数商在饱和区溢出，在零附近相减又损失精度。

**问题后果**　大输入可能返回 NaN，极小值和负零可能丢失。

**如何修复**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**修复的依赖关系**　可单独修正 FP32 的溢出和近零误差，低精度数学修复也会改动同一 tanh 实现。先报 FP32 tanh 饱和与符号零 Issue。若分开提交，先提交 FP32 tanh PR，再由低精度重载与向量 tanh PR 补差异，避免重复修改设备库。

**复现包**　`U05-repro.zip`。解压后运行 `pytest -q test_kl3_tanh_saturation.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。普通及 TLE 标量、向量回归 0/4 → 4/4，覆盖饱和、非有限值和符号零。
