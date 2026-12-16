# [BACKEND] Preserve output columns in ordinary and TLE KL3 reductions

**问题定位**　`TileAnalysis.cpp` 中，沿轴 0 归约时，编译器连同输出列一起折叠。

**问题后果**　8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。

**如何修复**　只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。

**修复的依赖关系**　按轴归约可独立修复。它提供的私有 LM 64 字节对齐也用于同步复制，两条路径共用这项内存布局要求。

**复现包**　`U26e-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。普通及 TLE 按轴归约 138/138，缓存编译 6/6。嵌套 Welford 未覆盖。
