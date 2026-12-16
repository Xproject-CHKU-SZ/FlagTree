# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

**问题定位**　`compiler.py` 中，P800 后端把 SM86 兼容参数当作真实 XPU 架构号。

**问题后果**　LLVM 找不到 xpu86，内核无法编译。

**如何修复**　确认当前设备是 KL3 后，采用驱动返回的目标。

**修复的依赖关系**　`U12.patch` 无前置补丁。

**复现包**　`U12-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。两种入口都解析为 KL3，实际发射的求和均为 561。
