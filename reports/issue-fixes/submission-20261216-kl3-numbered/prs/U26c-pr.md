# [BACKEND] Honor descriptor padding for short cluster GM-to-LM copies

**关联 Issue**　U26c · 行尾短拷贝留下旧数据，FP16/BF16 行和错误（待补官方编号）

**问题定位**　【数值错误】复制的数据不足一整行时，剩余位置可能留下上次的数据，导致求和错误。 `LoadStoreOpToLLVM.cpp` 中，短 DMA 只写有效前缀，忽略描述符指定的填充值。

**问题后果**　FP16 和 BF16 行和可能混入上轮残留值。

**如何修复**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**修复的依赖关系**　短 DMA 的尾部填充取决于描述符的零或 NaN 语义，与整块同步复制前的旧写入处理（Issue 稿 U26h，PR 稿 U26h）无关。

**复现包**　`U26c-repro.zip`。用 `large.py` 复现原输入。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。回归 7/29 → 29/29。大输入 FP16、BF16 错行数各由 600 降至 0。

![执行结果（历史验证回执摘录）](../screenshots/U26c.png)
