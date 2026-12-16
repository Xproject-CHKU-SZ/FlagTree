# [XPU] 连续归约错误复用共享累加器

**问题定位**　`UnrollControl.cpp` 中，同一循环中均值、中心平方和和计数按不同宽度切片。

**问题后果**　后续 Welford 合并时参数形状不同。

**如何修复**　按实际使用点同步切分初值、循环状态和合并结果。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_guarded_reductions.py`。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。条件归约与共享索引的组合编译 0/12 → 12/12，未据此判断整模精度。
