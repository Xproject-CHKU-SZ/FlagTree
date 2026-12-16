# [BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering

**关联 Issue**　U27a · 每核 32 字节、三级流水的归约生成错误地址空间的指针（待补官方编号）

**问题定位**　【编译问题】使用多个缓冲区轮流处理数据时，编译器丢失了当前缓冲区所属的内存区域。 `LoadStoreOpToLLVM.cpp` 中，生成标量地址时丢失了当前流水缓冲区的地址空间。

**问题后果**　每核 32 字节、三级流水的 FP32 归约编译失败。

**如何修复**　计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。

**修复的依赖关系**　无其他修复依赖。当前轮转缓冲区已携带正确地址空间，地址计算可直接沿用其指针类型。

**复现包**　`U27a-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。列宽 8、16 各测 1 至 3 级流水，5/6 → 6/6。每种配置的 64 个行和均正确。

![执行结果（历史验证回执摘录）](../screenshots/U27a.png)
