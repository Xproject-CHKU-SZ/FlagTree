# [TLE][XPU] Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3

**问题定位**　`TLECoreTiling.cpp` 分块后未同步私有 LM 写入谓词。BF16 按列选择可能错位，同步复制还可能读到旧值。

**问题后果**　`tt.store` 布局校验失败。仅修谓词和逐元素写入后，宽 256、512 的 FP16、BF16 行和仍错误。

**如何修复**　转换谓词并逐元素保护写入，按 64 字节对齐 LM，保持 BF16 通道顺序，仅在同步复制到私有 LM 前加写屏障。

**修复的依赖关系**　宽块同步复制依赖私有 LM 的 64 字节对齐，否则行和会混入旧值。整合版已包含对齐。如同时修复按轴归约，先报归约丢列 Issue，再报掩码写入与行和错误。只修写入时直接报后者。基线直接提交含对齐的写入 PR。两项都提交时，先合入按轴归约 PR，再提交不重复对齐的写入增量 PR。

**复现包**　`U26h-repro.zip`。新增用例见 `test_tle_masked_lm.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，PyTorch 2.9.0+cu129。基线掩码写编译 0/6。仅修写入后新增实卡用例 8/24，16 项失败的最大绝对误差为 469～1925，超过漏清零上限 323。两条完整修订各 24/24，保护区完好。
