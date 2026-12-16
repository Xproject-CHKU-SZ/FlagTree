# [XPU CoreTiling] 在线 Softmax 累计分母后，地址计算的布局验证失败

**问题定位**　【编译问题】分段计算 Softmax 后，编译器无法确定结果该写到哪一行。 `CoreTiling · tt.addptr` 中，循环结果丢失行索引来源，指针与偏移布局不同。

**问题后果**　编译在 tt.addptr 的布局检查处中止。

**如何修复**　从写回指针追踪行索引来源，使循环结果的偏移和基址采用同一布局。

**修复的依赖关系**　无

**复现包**　`U08a-repro.zip`。解压后运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。原始 IR 的 `tt.addptr` 布局错误消失。二维变体逐项检查无超差，原始 IR 仅验证编译。
