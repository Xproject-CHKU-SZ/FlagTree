# [BACKEND] Bound XPU kernel entry names before ELF conversion

**问题定位**　`compiler.py · triton_xpu.cc` 中，编译缓存和 ELF 转换直接以完整内核名命名文件。

**问题后果**　文件名超过系统长度限制，编译或发射失败。

**如何修复**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**修复的依赖关系**　长文件名可独立修复。它和 BF16 舍入修复（#1643）都改动 `triton_xpu.cc`，重叠仅涉及源码上下文。

**复现包**　`M09-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。长度 12、228、287 的入口均可编译和发射，3 组各 128 个输出均正确。
