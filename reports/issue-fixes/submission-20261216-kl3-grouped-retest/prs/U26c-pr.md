# [BACKEND] Honor descriptor padding for short cluster GM-to-LM copies

**关联 Issue**　U26c · 行尾短拷贝留下旧数据，FP16/BF16 行和错误（待补官方编号）

**问题定位**　【数值错误】复制的数据不足一整行时，剩余位置可能留下上次的数据，导致求和错误。`LoadStoreOpToLLVM.cpp` 中，短 DMA 只写有效前缀，忽略描述符指定的填充值。

**问题后果**　FP16 和 BF16 行和可能混入上轮残留值。

**如何修复**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**修复的依赖关系**　无

**复现包**　`U26c-repro.zip`。用 `large.py` 复现原输入。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 离线探针 2/2、2 组实卡待测。本修复 离线探针 2/2、实卡 29/29、U26c.large 实卡 1/1。

![本轮验证回执摘录](../screenshots/U26c.png)
