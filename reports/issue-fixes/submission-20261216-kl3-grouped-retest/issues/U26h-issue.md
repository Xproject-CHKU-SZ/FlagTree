# [TLE][XPU] Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3

**问题定位**　【编译与数值问题】按条件写入本地内存可能无法编译。即使能写入，复制较宽的数据块后仍可能算错行和。`TLECoreTiling.cpp` 分块后未同步私有 LM 写入谓词。BF16 按列选择可能错位，同步复制还可能读到旧值。

**问题后果**　`tt.store` 布局校验失败。仅修谓词和逐元素写入后，宽 256、512 的 FP16、BF16 行和仍错误。

**如何修复**　转换谓词并逐元素保护写入，按 64 字节对齐 LM，保持 BF16 通道顺序，仅在同步复制到私有 LM 前加写屏障。

**修复的依赖关系**　无

**复现包**　`U26h-repro.zip`。新增用例见 `test_tle_masked_lm.py`。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 主机套件 6/12、U26h.original 实卡 2/12。本修复 主机套件 12/12、实卡 88/88。组合对照 主机套件 12/12、U26h.alternate 实卡 80/80。单列掩码写、边界保护和连续换输入，另核对替代补丁顺序。
