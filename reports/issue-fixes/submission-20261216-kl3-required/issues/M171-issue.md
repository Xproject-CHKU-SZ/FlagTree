# [XPU] 导入的等宽张量位转换被拒绝

**问题定位**　【编译问题】归一化计算只想按另一种类型读取同一串二进制位，编译器却无法处理这种转换。 `KL3Elementwise.cpp` 中，导入的 arith.bitcast 未进入后端已支持的位转换路径。

**问题后果**　含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**如何修复**　同形、同布局、等位宽时规范化为 tt.bitcast。

**修复的依赖关系**　位运算补丁用 BF16 舍入修复（Issue #1642，PR #1643）添加的 `SDNNRounding.cpp` 和主机描述符修复（Issue 稿 U38，PR 稿 U38）添加的 `KL3Storage.cpp` 定位新增条目，缺少这些行时补丁无法直接应用。

**复现包**　`words-r3-repro.zip`。运行 `test_xpu_tensor_bitcast.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。位重解释编译 0/6 → 6/6，完整组合实卡位型与保护区 6/6。
