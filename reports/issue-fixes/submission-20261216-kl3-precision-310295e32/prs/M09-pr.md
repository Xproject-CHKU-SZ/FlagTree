# [BACKEND] Bound XPU kernel entry names before ELF conversion

**关联 Issue**　M09 · 较长的内核入口名使汇编缓存和 ELF 转换报文件名过长（待补官方编号）

**问题定位**　【编译问题】内核名称过长时，生成的文件名超出系统限制，计算还没开始就会失败。`compiler.py · triton_xpu.cc` 中，编译缓存和 ELF 转换直接以完整内核名命名文件。

**问题后果**　文件名超过系统长度限制，编译或发射失败。

**如何修复**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**修复的依赖关系**　无

**复现包**　`M09-repro.zip`。解压后运行 `python3 repro.py`。补充验证见 `M09-precision.zip`。

**本地测试环境与结果**　官方基线 `310295e32`，XPU Release，Python 3.10，目标 P800 KL3。基线离线探针 1/3。修复后离线探针 3/3、实卡 1/1。长入口另测 FP16 与 BF16 4/4。

![本轮验证回执摘录](../screenshots/M09.png)
