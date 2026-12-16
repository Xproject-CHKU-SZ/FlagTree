# [BACKEND] Support indexed local pointers in XPU TLE DSA

**问题定位**　`tle_supported.py` 未在 XPU 的 `tle.dsa` 下导出 `local` 和 `local_ptr`。

**问题后果**　指定 `scope=tle.dsa.local` 的内核无法编译。

**如何修复**　复用本地分配和索引接口，拒绝将 SDNN 缓冲区当作普通指针。

**修复的依赖关系**　仅需 `U16.patch`。#1111 对应 Ascend，本次只覆盖 XPU。

**复现包**　`U16-repro.zip`。解压后运行 `pytest -q test_xpu_dsa_local_ptr.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。总通过数从 19/42 提升至 42/42，其中编译、接口和诊断 23 项，实卡读写 19 项。
