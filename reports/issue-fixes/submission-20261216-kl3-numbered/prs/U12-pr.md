# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

**关联 Issue**　U12 · P800 上显式传入 SM86 兼容目标会选择不存在的 xpu86（待补官方编号）

**问题定位**　【编译问题】P800 把兼容参数当成了实际硬件型号，编译器因此查找一个不存在的目标。 `compiler.py` 中，P800 后端把 SM86 兼容参数当作真实 XPU 架构号。

**问题后果**　LLVM 找不到 xpu86，内核无法编译。

**如何修复**　确认当前设备是 KL3 后，采用驱动返回的目标。

**修复的依赖关系**　依赖驱动返回实际 KL3 目标。SM86 只是兼容参数，不能直接作为 XPU 架构号。该查询接口已存在。

**复现包**　`U12-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。两种入口都解析为 KL3，实际发射的求和均为 561。

![执行结果（历史验证回执摘录）](../screenshots/U12.png)
