# [XPU] SDNN 无法降低掩码单样本 Welford

**问题定位**　`SDNNRounding.cpp` 中，后端缺少对单位权重三结果归约的等价实现。

**问题后果**　同一归一化图在 tt.reduce 停止编译。

**如何修复**　限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。

**修复的依赖关系**　`F24 → rows-after-1643 → rounding-after-1643 → U33 → U37`。行统计依赖行同步，负零依赖缓存键和常量构造。

**复现包**　`rounding-r3-repro.zip`。运行 `test_sdnn_masked_welford.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。掩码统计 0/54，仅加类型修订 18/54，补齐行布局和同步后 54/54。
