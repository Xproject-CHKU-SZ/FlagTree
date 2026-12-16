# [BACKEND] Fix SDNN SiLU table lookup and wide-input accuracy

**关联 Issue**　#1651

**问题定位**　【编译与精度问题】首次编译 SiLU 激活函数时可能找不到查表实现。输入范围较宽时，近似误差还会增大。`compiler.py · make_ewtable` 中，SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。

**问题后果**　首次编译报 KeyError，宽区间查表外推还会增大误差。

**如何修复**　注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。

**修复的依赖关系**　无

**复现包**　`U07-repro.zip`。解压后按包内 `README.md` 运行。

**本地测试环境与结果**　官方基线 `19c3e5ba5`，XPU Release，Python 3.10，目标 P800 KL3。基线 离线探针 0/1、1 组实卡待测。本修复 离线探针 1/1、实卡 35/35、U07.timing 实卡 1/1。

![本轮验证回执摘录](../screenshots/U07.png)
