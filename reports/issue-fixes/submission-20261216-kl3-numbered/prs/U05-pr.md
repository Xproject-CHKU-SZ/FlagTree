# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

**关联 Issue**　U05 · FP32 tanh 在饱和区返回 NaN，零附近丢失符号或有效位（待补官方编号）

**问题定位**　【数值错误】双曲正切本应在大输入时接近正负 1，却可能得到无效数值。极小输入的符号也可能丢失。 `trigonometric.xpu` 中，指数商在饱和区溢出，在零附近相减又损失精度。

**问题后果**　大输入可能返回 NaN，极小值和负零可能丢失。

**如何修复**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**修复的依赖关系**　FP32 tanh 可独立修复。低精度标量 tanh（Issue 稿 M192，PR 稿 M174）也使用该 FP32 实现，因而共享饱和与近零处理逻辑。

**复现包**　`U05-repro.zip`。解压后运行 `pytest -q test_kl3_tanh_saturation.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。普通及 TLE 标量、向量回归 0/4 → 4/4，覆盖饱和、非有限值和符号零。

![执行结果（历史验证回执摘录）](../screenshots/U05.png)
