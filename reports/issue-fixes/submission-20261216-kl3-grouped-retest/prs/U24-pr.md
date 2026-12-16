# [BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow

**关联 Issue**　U24 · 公开 FP32 exp2 的双精度计算拖慢 SiLU，正溢出还会返回 0（待补官方编号）

**问题定位**　【精度与性能问题】计算 2 的幂时，正向溢出本应得到正无穷，却返回零。常用范围还存在额外开销。`trigonometric.xpu` 中，公开设备函数在常用区间走软件双精度路径，正溢出分支返回零。

**问题后果**　正溢出结果错误，调用该函数的 SiLU 也变慢。

**如何修复**　常用区间用 FP32 多项式，边界继续查表，正溢出返回正无穷。

**修复的依赖关系**　无

**复现包**　`U24-repro.zip`。解压后运行 `pytest -q test_public_exp2.py`。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 离线探针 1/1、1 组实卡待测。本修复 离线探针 1/1、实卡 1/1、U24.paired 实卡 1/1。

![本轮验证回执摘录](../screenshots/U24.png)
