# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

**关联 Issue**　U12 · P800 上显式传入 SM86 兼容目标会选择不存在的 xpu86（待补官方编号）

**问题定位**　【编译问题】P800 把兼容参数当成了实际硬件型号，编译器因此查找一个不存在的目标。`compiler.py` 中，P800 后端把 SM86 兼容参数当作真实 XPU 架构号。

**问题后果**　LLVM 找不到 xpu86，内核无法编译。

**如何修复**　确认当前设备是 KL3 后，采用驱动返回的目标。

**修复的依赖关系**　无

**复现包**　`U12-repro.zip`。解压后运行 `python3 repro.py`。补充验证见 `U12-precision.zip`。

**本地测试环境与结果**　官方 `310295e32`，XPU Release，Python 3.10，P800 KL3。基线将兼容参数解析为 arch=86，LLVM 无法编译。修复后兼容参数与实际设备参数均解析为 arch=3，两次回读和均为 561。补测 FP16、BF16 输入的两种目标 4/4。

![本轮验证回执摘录](../screenshots/U12.png)
