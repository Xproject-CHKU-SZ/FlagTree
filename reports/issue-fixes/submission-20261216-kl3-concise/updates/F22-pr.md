# [BACKEND] Check element types before folding XPU broadcast constants

**问题定位**　`Ops.cpp · BroadcastOp::fold` 中，折叠前未核对源常量和目标元素类型。

**问题后果**　f32 常量广播到向量时触发 resizeSplat 断言，在线 Softmax 编译中止。

**如何修复**　只折叠元素类型相同的常量，否则保留广播操作。

**修复的依赖关系**　关联 Issue #1640。无前置补丁，仅改广播折叠。

**复现包**　`F22-repro.zip`。运行 `test_broadcast_splat_fold.py`。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。原版触发断言，修订后广播折叠 1/1，原始和缩减 IR 均通过校验。
