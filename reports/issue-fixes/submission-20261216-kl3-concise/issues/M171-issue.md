# [XPU] 导入的等宽张量位转换被拒绝

**问题定位**　`KL3Elementwise.cpp` 中，导入的 arith.bitcast 未进入后端已支持的位转换路径。

**问题后果**　含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**如何修复**　同形、同布局、等位宽时规范化为 tt.bitcast。

**修复的依赖关系**　`F24 → U38-after-rounding → words-after-U38 → jit-after-typed`。末片用于正负零。

**复现包**　`words-r3-repro.zip`。运行 `test_xpu_tensor_bitcast.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。位重解释编译 0/6 → 6/6，完整组合实卡位型与保护区 6/6。
