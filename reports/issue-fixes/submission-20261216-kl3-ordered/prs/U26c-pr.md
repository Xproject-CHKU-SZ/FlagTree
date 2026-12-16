# [BACKEND] Honor descriptor padding for short cluster GM-to-LM copies

**问题定位**　`LoadStoreOpToLLVM.cpp` 中，短 DMA 只写有效前缀，忽略描述符指定的填充值。

**问题后果**　FP16 和 BF16 行和可能混入上轮残留值。

**如何修复**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**修复的依赖关系**　短复制漏填尾部可独立修复。整块复制前排空旧写入解决的是另一条路径。先报短 DMA 尾部残留 Issue，再提交按描述符补零或 NaN 的 PR，无需先合入整块复制屏障。

**复现包**　`U26c-repro.zip`。用 `large.py` 复现原输入。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。回归 7/29 → 29/29。大输入 FP16、BF16 错行数各由 600 降至 0。
