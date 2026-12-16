# [XPU] 三维 Softmax 单元素索引形状冲突

**问题定位**　`Legalize.cpp` 中，退化维度的单元素范围在广播后保留了错误形状。

**问题后果**　三维 bias、mask 和 Softmax 的索引相加出现类型冲突。

**如何修复**　在合法化时等价折叠单元素范围，按目标秩重建索引。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_guarded_reductions.py`。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。三维单轴索引的组合编译从 0/12 提升至 12/12。
