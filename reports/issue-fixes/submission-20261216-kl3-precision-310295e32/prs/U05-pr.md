# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

**关联 Issue**　U05 · FP32 tanh 在饱和区返回 NaN，零附近丢失符号或有效位（待补官方编号）

**问题定位**　【数值错误】双曲正切本应在大输入时接近正负 1，却可能得到无效数值。极小输入的符号也可能丢失。`trigonometric.xpu` 中，指数商在饱和区溢出，在零附近相减又损失精度。

**问题后果**　大输入可能返回 NaN，极小值和负零可能丢失。

**如何修复**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**修复的依赖关系**　无

**复现包**　`U05-repro.zip`。解压后运行 `pytest -q test_kl3_tanh_saturation.py`。补充验证见 `U05-precision.zip`。

**本地测试环境与结果**　官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3。基线离线探针 1/1、实卡 0/4。修复后离线探针 1/1、实卡 4/4。全部 BF16 编码扩为 FP32 后核对 tanh 1/1。

![本轮验证回执摘录](../screenshots/U05.png)
