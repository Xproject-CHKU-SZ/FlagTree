# [BACKEND] Preserve output columns in ordinary and TLE KL3 reductions

**关联 Issue**　U26e · 普通 8×1024 沿轴 0 归约被缩成 128 列，导致编译失败（待补官方编号）

**问题定位**　【编译问题】逐列求和本应为每一列保留一个结果，编译器却把不同列分到了同一位置。`TileAnalysis.cpp` 中，沿轴 0 归约时，编译器连同输出列一起折叠。

**问题后果**　8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

**如何修复**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**修复的依赖关系**　无

**复现包**　`U26e-repro.zip`。解压后按包内 `README.md` 运行。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。普通及 TLE 按轴归约 138/138，缓存编译 6/6。嵌套 Welford 未覆盖。

![执行结果（历史验证回执摘录）](../screenshots/U26e.png)
