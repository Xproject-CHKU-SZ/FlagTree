# [BACKEND] Reduce lane extracts in KL3 FP32 vector exp

**问题定位**　`KL3GroupedExp.cpp` 中，KL3 逐个提取 16 个 FP32 通道，再拼回向量。

**问题后果**　2048 × 2048 Add + Softmax 含 1,138 条提取指令，增加数据搬运。

**如何修复**　经核私有内存成组搬运，保留逐元素指数运算。

**修复的依赖关系**　关联 Issue #1645。无前置补丁，仅覆盖 KL3 FP32 向量指数。

**复现包**　`N01-repro.zip`。用 `repro_n01.py` 检查指令和图回放。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。向量指数回归 2/2，另 5 项数值检查通过。2048×2048 图回放中位 113.39 µs，仍慢于 eager 的 77.46 µs。
