# [XPU] Lower in-kernel tensor descriptors for BF16 tile staging

**关联 Issue**　U13 · 核内描述符未转换，BF16 复制和 Bias + GELU 暂存无法编译（待补官方编号）

**问题定位**　【编译问题】内核按行距和偏移复制数据时，XPU 后端没有转换核内创建的张量描述符。Bias + GELU 还会用 FP32 寄存器读写要求 BF16 的全局内存。

**问题后果**　带列偏移的 BF16 复制无法生成搬运指令，Bias + GELU 会在读写暂存块时触发类型错误。

**如何修复**　在 `LoadStoreOpToLLVM.cpp` 中转换描述符基址、范围、行距与偏移。在 `TritonToTritonXPUPass.cpp` 中让满足对齐要求的连续二维 BF16 块通过描述符搬运。暂存会生成 `MakeTensorDescOp`，只有前一步能把它转换为设备可执行的复制操作。

**修复的依赖关系**　无

**复现包**　`U13-U14-repro.zip`。解压后按根目录说明分别运行两个子目录的用例。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 描述符 离线探针 0/1、BF16 暂存 离线探针 1/4、BF16 暂存 主机套件 10/11、BF16 暂存 实卡 2/8。仅前段修复 描述符 离线探针 1/1、BF16 暂存 离线探针 1/4、1 组实卡待测。本修复 描述符 离线探针 1/1、BF16 暂存 离线探针 4/4、BF16 暂存 主机套件 11/11、描述符 实卡 1/1、BF16 暂存 实卡 8/8。

![本轮验证回执摘录](../screenshots/U13.png)
