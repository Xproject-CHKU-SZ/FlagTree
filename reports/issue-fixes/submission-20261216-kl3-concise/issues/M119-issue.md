# [XPU] Welford 循环跨区域引用无效值

**问题定位**　`UnrollControl.cpp` 中，展开循环后值映射跨越了有效支配范围。

**问题后果**　32×64 分块在 SSA 校验阶段被拒绝。

**如何修复**　同步映射循环初值、区域参数和结果，确保定义支配使用点。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_guarded_reductions.py`。

**本地测试环境与结果**　基线 `c4133920e`，XPU Release，LLVM 22 / XTDK 19，仅主机或离线验证。条件归约与共享索引的组合编译 0/12 → 12/12。未单独测量各变换的贡献。
