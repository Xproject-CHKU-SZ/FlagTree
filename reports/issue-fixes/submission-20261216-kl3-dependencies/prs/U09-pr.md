# [TEST] Cover both branch orders in sliced XPU Add + LayerNorm

**问题定位**　`scf.if` 分支切片的回归用例缺少分支互换后的全网格验证。

**问题后果**　布局问题复发时，Add + LayerNorm 可能编译失败或写错结果。

**如何修复**　对 3 份 TTIR 交换分支并反转条件，逐项比较输出和保护区。

**修复的依赖关系**　依托 #1797 修复后的分支布局。这里验证互换分支后仍能在完整网格上正确写回，仅增加测试。

**复现包**　`U09-repro.zip`。解压后运行 `pytest -q test_sliced_layer_norm_branches.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。3 份原图和 3 份分支互换图均通过，2048×2048 全网格输出及保护区 6/6。
