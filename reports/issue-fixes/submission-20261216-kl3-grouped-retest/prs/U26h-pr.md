# [TLE][BACKEND] Preserve masked private LM writes and synchronous copy ordering on XPU

**关联 Issue**　U26h · Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3（待补官方编号）

**问题定位**　【编译与数值问题】按条件写入本地内存可能无法编译。即使能写入，复制较宽的数据块后仍可能算错行和。`TLECoreTiling.cpp` 未转换私有 LM 写入掩码，`Vectorize.cpp` 可能打乱 BF16 通道，旧写入还会与同步 DMA 冲突。

**问题后果**　掩码写入无法编译。仅修写入后，宽 256、512 的掩码写和 `tl.where` 均会算错行和。

**如何修复**　在写入点转换谓词并保留加载顺序。`LoadStoreOpToLLVM.cpp` 逐元素保护写入，按 64 字节对齐，仅在同步复制到私有 LM 前插入 `mfence`。

**修复的依赖关系**　无

**复现包**　`U26h-repro.zip`。新增用例见 `test_tle_masked_lm.py`。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 主机套件 6/12、U26h.original 实卡 2/12。本修复 主机套件 12/12、实卡 88/88。组合对照 主机套件 12/12、U26h.alternate 实卡 80/80。单列掩码写、边界保护和连续换输入，另核对替代补丁顺序。

![本轮验证回执摘录](../screenshots/U26h.png)
