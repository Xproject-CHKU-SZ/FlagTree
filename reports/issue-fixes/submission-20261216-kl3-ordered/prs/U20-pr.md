# [LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial

**问题定位**　`05-layer-norm.py` 中，教程前向直接累加带大偏置的 FP32 输入。

**问题后果**　均值误差传入方差，归一化结果超差。

**如何修复**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**修复的依赖关系**　仅调整教程前向的求和次序，不依赖 XDNN 归约实现。先提交“高偏置输入的 LayerNorm 前向超差” Issue，再提交“教程前向先按行中心化” PR。

**复现包**　`U20-repro.zip`。先用 `extract_forward.py` 提取教程前向，再运行 `repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。仅测教程前向。524,288 项对照 CPU FP64，恒等仿射超差 191 → 0，随机仿射始终为 0。
