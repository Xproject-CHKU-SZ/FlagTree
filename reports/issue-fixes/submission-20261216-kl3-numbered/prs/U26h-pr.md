# [TLE][BACKEND] Preserve masked private LM writes and synchronous copy ordering on XPU

**关联 Issue**　U26h · Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3（待补官方编号）

**问题定位**　【编译与数值问题】按条件写入本地内存可能无法编译。即使能写入，复制较宽的数据块后仍可能算错行和。 `TLECoreTiling.cpp` 未转换私有 LM 写入掩码，`Vectorize.cpp` 可能打乱 BF16 通道，旧写入还会与同步 DMA 冲突。

**问题后果**　掩码写入无法编译。仅修写入后，宽 256、512 的掩码写和 `tl.where` 均会算错行和。

**如何修复**　在写入点转换谓词并保留加载顺序。`LoadStoreOpToLLVM.cpp` 逐元素保护写入，按 64 字节对齐，仅在同步复制到私有 LM 前插入 `mfence`。

**修复的依赖关系**　宽块同步复制依赖私有 LM 的 64 字节对齐，否则行和可能混入旧值。本修复已包含该对齐，与按轴归约修复（Issue 稿 U26e，PR 稿 U26e）共用这项改动，不依赖归约算法。

**复现包**　`U26h-repro.zip`。新增用例见 `test_tle_masked_lm.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，PyTorch 2.9.0+cu129。基线掩码写编译 0/6。仅修写入后编译 12/12，实卡原例 4/12、新增 8/24。两条修订各通过原回归 56/56、新增 24/24，输入及保护区完好。最小修订另通过 8 组换输入。性能未测。

![执行结果（历史验证回执摘录）](../screenshots/U26h.png)
