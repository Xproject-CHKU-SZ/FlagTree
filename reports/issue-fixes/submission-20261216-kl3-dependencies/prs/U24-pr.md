# [BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow

**问题定位**　`trigonometric.xpu` 中，公开设备函数在常用区间走软件双精度路径，正溢出分支返回零。

**问题后果**　正溢出结果错误，调用该函数的 SiLU 也变慢。

**如何修复**　常用区间用 FP32 多项式，边界继续查表，正溢出返回正无穷。

**修复的依赖关系**　无其他修复依赖。公开设备函数和 #1248 中的 cluster 底数转换走不同路径，正溢出发生在设备函数内部。

**复现包**　`U24-repro.zip`。解压后运行 `pytest -q test_public_exp2.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。正溢出和边界检查通过。同一进程只切换设备位码，20 轮 SiLU 中位耗时 15.545 → 0.795 ms。
