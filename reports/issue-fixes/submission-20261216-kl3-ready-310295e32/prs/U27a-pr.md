# [BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering

**关联 Issue**　U27a · 每核 32 字节、三级流水的归约生成错误地址空间的指针（待补官方编号）

**问题定位**　【编译问题】使用多个缓冲区轮流处理数据时，编译器丢失了当前缓冲区所属的内存区域。`LoadStoreOpToLLVM.cpp` 中，生成标量地址时丢失了当前流水缓冲区的地址空间。

**问题后果**　每核 32 字节、三级流水的 FP32 归约编译失败。

**如何修复**　计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。

**修复的依赖关系**　无

**复现包**　`U27a-repro.zip`。解压后运行 `python3 repro.py`。补充验证见 `U27a-precision.zip`。

**本地测试环境与结果**　官方 `310295e32`，XPU Release，Python 3.10，P800 KL3。6 种流水配置中，基线三阶段的一项丢失地址空间 2，编译失败。修复后 6 种配置均可执行且无数值偏差。另测 FP16、BF16 的两种列宽和三种流水级数 12/12。

![本轮验证回执摘录](../screenshots/U27a.png)
