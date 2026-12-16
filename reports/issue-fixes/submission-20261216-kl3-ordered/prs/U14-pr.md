# [BACKEND] Stage dense BF16 global tiles through descriptor DMA in TLE kernels

**问题定位**　`TritonToTritonXPUPass.cpp` 中，TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。

**问题后果**　Bias + GELU 读写时无法通过类型检查。

**如何修复**　用描述符 DMA 暂存满足对齐条件的连续二维块。

**修复的依赖关系**　暂存路径用核内描述符发起 DMA。若不能转换基址、行距和偏移，BF16 全局块仍无法读写。先报核内描述符复制失败 Issue，再报 Bias + GELU 类型错误。先合入核内描述符转换 PR，再提交连续 BF16 全局块暂存 PR。

**复现包**　`U14-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。U13 的描述符复制对照通过。组合后离线 11/11，实卡两种形状的读写从 2/8 提升到 8/8。
