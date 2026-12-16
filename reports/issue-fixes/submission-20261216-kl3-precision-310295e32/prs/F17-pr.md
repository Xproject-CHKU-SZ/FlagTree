# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

**关联 Issue**　#1248

**问题定位**　【数值错误】计算 2 的 3 次方应得到 8，设备却按自然指数算出了约 20.09。`LegalizeExternEW.cpp` 中，cluster 路径把 FP32 的 exp2 编译成自然指数。

**问题后果**　输入 3 得到 20.085537，正确值是 8。

**如何修复**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**修复的依赖关系**　无

**复现包**　`F17-repro.zip`。运行 `python3 reproduce.py`。补充验证见 `F17-precision.zip`。

**本地测试环境与结果**　官方 `310295e32`，XPU Release，Python 3.10，P800 KL3。基线 FP32 指数测试 0/2，原始复现输出也有偏差。修复后 FP32 测试 2/2，原始复现通过，输入 3 得到 8。输入先量化至 FP16 或 BF16，再转为 FP32 核对两种块宽 4/4。

![本轮验证回执摘录](../screenshots/F17.png)
