# [XPU] 循环布尔归约无法使用大分块

**问题定位**　`UnrollControl.cpp` 中，循环携带的布尔累加器未随区域内的值一起缩小。

**问题后果**　isinf 与 any 组合在大分块编译失败，被迫回退。

**如何修复**　同步切分循环状态、条件和退出值，保持原始布尔语义。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_region_tiles.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。循环状态与保护区同组回归 3/6 → 6/6。
