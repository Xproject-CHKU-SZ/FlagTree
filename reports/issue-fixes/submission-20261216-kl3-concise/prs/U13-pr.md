# [BACKEND] Lower in-kernel tensor descriptors for XPU TLE DMA

**问题定位**　`LoadStoreOpToLLVM.cpp` 中，XPU 转 LLVM 时漏掉了内核创建的张量描述符。

**问题后果**　带行距和列偏移的 BF16 复制无法编译。

**如何修复**　转换描述符基址，让 DMA 保留范围、行距和偏移。

**修复的依赖关系**　可独立应用 `U13.patch`。U14 的全局读写依赖本转换。

**复现包**　`U13-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。原版编译失败。修订后 15×128 个元素全部正确，区域外哨兵保持不变。
