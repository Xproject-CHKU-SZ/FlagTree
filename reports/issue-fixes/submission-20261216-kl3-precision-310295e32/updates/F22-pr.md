# [BACKEND] Check element types before folding XPU broadcast constants

**关联 Issue**　#1640

**问题定位**　【编译问题】将一个常量扩展到多个位置时，编译器没有先核对类型，导致 Softmax 编译中止。`Ops.cpp · BroadcastOp::fold` 中，折叠前未核对源常量和目标元素类型。

**问题后果**　f32 常量广播到向量时触发 resizeSplat 断言，在线 Softmax 编译中止。

**如何修复**　只折叠元素类型相同的常量，否则保留广播操作。

**修复的依赖关系**　无

**复现包**　`F22-repro.zip`。运行 `test_broadcast_splat_fold.py`。补充验证见 `F22-precision.zip`。

**本地测试环境与结果**　官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3。基线主机套件 0/1。修复后主机套件 1/1。另测 FP16、BF16、FP32 的广播类型与实卡读写 6/6。

![本轮验证回执摘录](../screenshots/F22.png)
