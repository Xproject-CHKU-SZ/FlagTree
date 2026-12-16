# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

**问题定位**　`LegalizeExternEW.cpp` 中，cluster 路径把 FP32 的 exp2 编译成自然指数。

**问题后果**　输入 3 得到 20.085537，正确值是 8。

**如何修复**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**修复的依赖关系**　`F17.patch` 可独立应用。已有 #1643 时需适配增量。仅处理 #1248 的底数错误。

**复现包**　`F17-repro.zip`。运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。输入 [1, 3] 得到 [2, 8]，块长 256 和 8192 均通过。解包问题需另查。
