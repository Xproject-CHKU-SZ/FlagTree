# [BACKEND] Bound XPU kernel entry names before ELF conversion

**问题定位**　`compiler.py · triton_xpu.cc` 中，编译缓存和 ELF 转换直接以完整内核名命名文件。

**问题后果**　文件名超过系统长度限制，编译或发射失败。

**如何修复**　超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。

**修复的依赖关系**　可独立修复。它与 BF16 舍入 #1643 都修改 `triton_xpu.cc`，组合时先合入 #1643，避免补丁上下文冲突。先报长内核名触发文件名上限的 Issue，再提交缩短缓存与 ELF 文件名的 PR。

**复现包**　`M09-repro.zip`。解压后运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。长度 12、228、287 的入口均可编译和发射，3 组各 128 个输出均正确。
