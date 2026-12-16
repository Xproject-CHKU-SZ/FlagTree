# [BACKEND] Support indexed local pointers in XPU TLE DSA

**关联 Issue**　U16 · TLE 缺少按索引访问本地缓冲区的指针接口（待补官方编号）

**问题定位**　【接口支持需求】在 XPU 上按索引访问本地缓冲区需要本地指针接口，缺少该接口时相关内核无法编译。 `tle_supported.py` 未在 XPU 的 `tle.dsa` 下导出 `local` 和 `local_ptr`。

**问题后果**　使用 `scope=tle.dsa.local` 的内核无法编译，已有的本地缓冲区也无法通过这组接口按索引访问。

**如何修复**　复用本地分配和索引接口，拒绝将 SDNN 缓冲区当作普通指针。

**修复的依赖关系**　复用 XPU 既有的本地分配和索引接口。Ascend 的本地指针问题（Issue #1111）属于另一后端，XPU 实现不依赖该修复。

**复现包**　`U16-repro.zip`。解压后运行 `pytest -q test_xpu_dsa_local_ptr.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。总通过数从 19/42 提升至 42/42，其中编译、接口和诊断 23 项，实卡读写 19 项。

![执行结果（历史验证回执摘录）](../screenshots/U16.png)
