# [LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial

**关联 Issue**　U20 · FP32 LayerNorm 对高偏置输入的前向结果超差（待补官方编号）

**问题定位**　【精度问题】一行数据都带有很大的公共偏移时，均值中的微小误差会放大归一化偏差。`05-layer-norm.py` 中，教程前向直接累加带大偏置的 FP32 输入。

**问题后果**　均值误差传入方差，归一化结果超差。

**如何修复**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**修复的依赖关系**　无

**复现包**　`U20-repro.zip`。先用 `extract_forward.py` 提取教程前向，再运行 `repro.py`。

**本地测试环境与结果**　官方 `310295e32`，XPU Release，Python 3.10，P800 KL3。无仿射时，超差数由 191 降到 0，最大绝对误差由 0.000345 降到 1.24e-06。带仿射时两版均无超差。本项验证 FP32 路径。

![本轮验证回执摘录](../screenshots/U20.png)
