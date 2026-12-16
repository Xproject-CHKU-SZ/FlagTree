# [XPU] 三维 ExpandDims 保留整宽来源

**问题定位**　`UnrollControl.cpp` 中，展开后继续沿用切片前的来源维度和布局。

**问题后果**　三维索引升维、广播发生形状冲突。

**如何修复**　按实际插入轴和切片后的形状重建升维与关联布局。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_guarded_reductions.py`。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。三维单轴索引同组编译 0/12 → 12/12。
