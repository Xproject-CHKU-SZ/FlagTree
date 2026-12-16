# [TEST] Cover both branch orders in sliced XPU Add + LayerNorm

**关联 Issue**　U09 · Add + LayerNorm 交换等价分支后缺少完整输出回归测试（待补官方编号）

**问题定位**　【回归测试需求】交换两个分支并反转判断条件，计算结果应当不变。现有测试没有覆盖这一等价写法的全部输出位置。涉及 `scf.if` 分支切片。

**问题后果**　一旦分支布局问题复发，仅测原来的分支顺序可能漏掉编译失败、结果错误或越界写入。

**如何修复**　对 3 份 TTIR 交换分支并反转条件，逐项比较输出和保护区。

**修复的依赖关系**　无

**复现包**　`U09-repro.zip`。解压后运行 `pytest -q test_sliced_layer_norm_branches.py`。

**本地测试环境与结果**　官方 `310295e32`，XPU Release，Python 3.10，P800 KL3。三组 TTIR 各核对两种分支顺序。基线和修订版的离线测试及实卡测试各为 6/6。本项只补覆盖。本项验证 FP32 路径。

![本轮验证回执摘录](../screenshots/U09.png)
