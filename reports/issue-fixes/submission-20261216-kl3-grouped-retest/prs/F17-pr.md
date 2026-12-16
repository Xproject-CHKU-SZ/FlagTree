# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

**关联 Issue**　#1248

**问题定位**　【数值错误】计算 2 的 3 次方应得到 8，设备却按自然指数算出了约 20.09。`LegalizeExternEW.cpp` 中，cluster 路径把 FP32 的 exp2 编译成自然指数。

**问题后果**　输入 3 得到 20.085537，正确值是 8。

**如何修复**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**修复的依赖关系**　无

**复现包**　`F17-repro.zip`。运行 `python3 reproduce.py`。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 离线探针 2/2、实卡 0/2、F17.origin 实卡 未生成分项结果（退出码 1）。本修复 离线探针 2/2、实卡 2/2、F17.origin 实卡 1/1。

![本轮验证回执摘录](../screenshots/F17.png)
