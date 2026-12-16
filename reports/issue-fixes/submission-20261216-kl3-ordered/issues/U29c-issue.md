# [XPU SDNN] 归一化内核无法链接 math_rsqrt，替换表达式后仍有错值

**问题定位**　`device/CMakeLists.txt · SDNNRowContracts.cpp` 中，设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。

**问题后果**　原式无法链接，改写成 1/sqrt 后仍有数值错误。

**如何修复**　打包与 SDNN 目标匹配的 xpu3s 位码，再统一行缓冲布局与逐行广播。

**修复的依赖关系**　依赖 BF16 正确舍入和共享加载，否则模式 3 的 1 行与 16 行用例无法编译。先更新 Issue #1642，再分别登记归一化错值、链接失败、两类事件错误和 INT64 搬运这 5 份 Issue。先合入 BF16 舍入 PR #1643，再提交统一位码、行布局、事件同步与整数搬运的 PR。

**复现包**　`U29c-repro.zip`。解压后运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。基线原式缺符号，改写后仍超差 456,251 项。补齐位码和行处理后，原式、改写式和 cluster 对照均无超差。
