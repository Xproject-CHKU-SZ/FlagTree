# [BACKEND] Stage dense BF16 global tiles through descriptor DMA in TLE kernels

**关联 Issue**　U14 · BF16 Bias + GELU 使用普通全局指针时在类型转换阶段失败（待补官方编号）

**问题定位**　【编译问题】计算 Bias + GELU 时，暂存数据的类型和内存读写要求不一致。`TritonToTritonXPUPass.cpp` 中，TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。

**问题后果**　Bias + GELU 读写时无法通过类型检查。

**如何修复**　用描述符 DMA 暂存满足对齐条件的连续二维块。

**修复的依赖关系**　BF16 暂存会生成 `MakeTensorDescOp`，需要核内张量描述符转换（Issue 稿 U13，PR 稿 U13）将基址、行距和偏移传给 DMA。

**复现包**　`U14-repro.zip`。解压后按包内 `README.md` 运行。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。在核内描述符转换可用的构建中，离线检查 11/11，两种形状的实卡读写从 2/8 提升至 8/8。

![执行结果（历史验证回执摘录）](../screenshots/U14.png)
