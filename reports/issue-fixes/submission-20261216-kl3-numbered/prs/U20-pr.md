# [LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial

**关联 Issue**　U20 · FP32 LayerNorm 对高偏置输入的前向结果超差（待补官方编号）

**问题定位**　【精度问题】一行数据都带有很大的公共偏移时，均值中的微小误差会放大归一化偏差。 `05-layer-norm.py` 中，教程前向直接累加带大偏置的 FP32 输入。

**问题后果**　均值误差传入方差，归一化结果超差。

**如何修复**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**修复的依赖关系**　无其他修复依赖。误差出在教程前向对大偏置输入的直接求和，未经过 XDNN 的分块归约。

**复现包**　`U20-repro.zip`。先用 `extract_forward.py` 提取教程前向，再运行 `repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。仅测教程前向。524,288 项对照 CPU FP64，恒等仿射超差 191 → 0，随机仿射始终为 0。

![执行结果（历史验证回执摘录）](../screenshots/U20.png)
