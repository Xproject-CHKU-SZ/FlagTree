# [TLE][BACKEND] Preserve masked private LM writes and synchronous copy ordering on XPU

**问题定位**　`TLECoreTiling.cpp` 未转换私有 LM 写入掩码，`Vectorize.cpp` 可能打乱 BF16 通道，旧写入还会与同步 DMA 冲突。

**问题后果**　掩码写入无法编译。仅修写入后，宽 256、512 的掩码写和 `tl.where` 均会算错行和。

**如何修复**　在写入点转换谓词并保留加载顺序。`LoadStoreOpToLLVM.cpp` 逐元素保护写入，按 64 字节对齐，仅在同步复制到私有 LM 前插入 `mfence`。

**修复的依赖关系**　宽块同步复制依赖私有 LM 的 64 字节对齐，否则行和会混入旧值。整合版已包含对齐。如同时修复按轴归约，先报归约丢列 Issue，再报掩码写入与行和错误。只修写入时直接报后者。基线直接提交含对齐的写入 PR。两项都提交时，先合入按轴归约 PR，再提交不重复对齐的写入增量 PR。

**复现包**　`U26h-repro.zip`。新增用例见 `test_tle_masked_lm.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，PyTorch 2.9.0+cu129。基线掩码写编译 0/6。仅修写入后编译 12/12，实卡原例 4/12、新增 8/24。两条修订各通过原回归 56/56、新增 24/24，输入及保护区完好。最小修订另通过 8 组换输入。性能未测。
