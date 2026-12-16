# [XPU] 二分查找展开后循环状态宽度冲突

**问题定位**　`UnrollControl.cpp` 中，while 内部值已切片，条件和循环参数仍用整宽张量。

**问题后果**　bucketize 无法通过类型检查。

**如何修复**　统一切分循环参数、条件转交的值和退出结果。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。解压后运行 `pytest -q test_xpu_region_tiles.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。循环状态与保护区同组回归 5/15 → 15/15。
