# [XPU SDNN] 归一化内核无法链接 math_rsqrt，替换表达式后仍有错值

**问题定位**　【链接与数值问题】归一化所需的平方根倒数函数无法链接。换成数学等价的写法后，仍可能读错行。 `device/CMakeLists.txt · SDNNRowContracts.cpp` 中，设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。

**问题后果**　原式无法链接，改写成 1/sqrt 后仍有数值错误。

**如何修复**　打包与 SDNN 目标匹配的 xpu3s 位码，再统一行缓冲布局与逐行广播。

**修复的依赖关系**　原式链接依赖匹配 SDNN 目标的 `math_rsqrt` 位码。逐行数值还依赖同一 PR 中的行距与广播修复（Issue 稿 U06，PR 稿 sdnn），单换位码仍会读错分母。

**复现包**　`U29c-repro.zip`。解压后运行 `python3 reproduce.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。基线原式缺符号，改写后仍超差 456,251 项。补齐位码和行处理后，原式、改写式和 cluster 对照均无超差。
