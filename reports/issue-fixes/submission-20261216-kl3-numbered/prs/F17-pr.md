# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

**关联 Issue**　#1248

**问题定位**　【数值错误】计算 2 的 3 次方应得到 8，设备却按自然指数算出了约 20.09。 `LegalizeExternEW.cpp` 中，cluster 路径把 FP32 的 exp2 编译成自然指数。

**问题后果**　输入 3 得到 20.085537，正确值是 8。

**如何修复**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**修复的依赖关系**　底数转换可独立修复。它和 BF16 舍入修复（Issue #1642，PR #1643，稿号 F24）改动同一降层文件，但指数底数不依赖 BF16 舍入。

**复现包**　`F17-repro.zip`。运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。输入 [1, 3] 得到 [2, 8]，块长 256 和 8192 均通过。解包问题需另查。

![执行结果（历史验证回执摘录）](../screenshots/F17.png)
