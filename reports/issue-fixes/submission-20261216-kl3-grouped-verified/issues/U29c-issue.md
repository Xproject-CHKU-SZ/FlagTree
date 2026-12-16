# [XPU SDNN] 归一化内核无法链接 math_rsqrt，替换表达式后仍有错值

**问题定位**　【链接与数值问题】归一化所需的平方根倒数函数无法链接。换成数学等价的写法后，仍可能读错行。`device/CMakeLists.txt · SDNNRowContracts.cpp` 中，设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。

**问题后果**　原式无法链接，改写成 1/sqrt 后仍有数值错误。

**如何修复**　打包与 SDNN 目标匹配的 xpu3s 位码，再统一行缓冲布局与逐行广播。

**修复的依赖关系**　无

**复现包**　`U29c-repro.zip`。解压后运行 `python3 reproduce.py`。

**本地测试环境与结果**　官方 `19c3e5ba5`，XPU Release，Python 3.10，P800 KL3。基线无法链接 math_rsqrt，替代计算仍有 456251 项偏差。含共享加载和行修复时两种计算都没有错值，最大绝对误差分别为 2.38×10⁻⁶、2.15×10⁻⁶。
