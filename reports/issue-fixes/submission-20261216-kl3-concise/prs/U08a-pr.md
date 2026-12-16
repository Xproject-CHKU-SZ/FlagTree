# [BACKEND] XPU 用输出指针追踪在线 Softmax 循环后的行索引

**问题定位**　`CoreTiling · tt.addptr` 中，循环结果丢失行索引来源，指针与偏移布局不同。

**问题后果**　编译在 tt.addptr 的布局检查处中止。

**如何修复**　从写回指针追踪行索引来源，使循环结果的偏移和基址采用同一布局。

**修复的依赖关系**　`U08a.patch` 无前置补丁。

**复现包**　`U08a-repro.zip`。解压后运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。原始 IR 由布局报错变为编译通过 1/1，二维分母变体实卡超差 0 项。
