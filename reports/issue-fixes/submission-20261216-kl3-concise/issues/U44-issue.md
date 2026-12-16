# [XPU] BF16 位重解释前被拓宽

**问题定位**　`KL3Elementwise.cpp` 中，将纯载荷链误判为需要提升到 FP32 的算术。

**问题后果**　16 位重解释失效，零和非有限值的位型可能改变。

**如何修复**　先检查使用链，对纯位搬运保留 16 位载荷和掩码。

**修复的依赖关系**　`F24 → U38-after-rounding → words-after-U38 → jit-after-typed`。末片用于正负零。

**复现包**　`words-r3-repro.zip`。运行 `test_reinterpret.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。位重解释编译 0/6 → 6/6。完整组合实卡位型与保护区 6/6。
