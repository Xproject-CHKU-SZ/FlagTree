# [BACKEND] Reduce lane extracts in KL3 FP32 vector exp

**关联 Issue**　#1645

**问题定位**　【性能问题】批量计算指数函数时，设备反复拆开再拼回同一组数据，增加了不必要的搬运。`KL3GroupedExp.cpp` 中，KL3 逐个提取 16 个 FP32 通道，再拼回向量。

**问题后果**　2048 × 2048 Add + Softmax 含 1,138 条提取指令，增加数据搬运。

**如何修复**　经核私有内存成组搬运，保留逐元素指数运算。

**修复的依赖关系**　无

**复现包**　`N01-repro.zip`。用 `repro_n01.py` 检查指令和图回放。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 离线探针 1/1、2 组实卡待测。本修复 离线探针 1/1、实卡 2/2、N01.timing 实卡 1/1。

![本轮验证回执摘录](../screenshots/N01.png)
