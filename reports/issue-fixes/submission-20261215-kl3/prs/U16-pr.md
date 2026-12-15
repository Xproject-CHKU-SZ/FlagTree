# [BACKEND] Support indexed local pointers in XPU TLE DSA

**修改**　复用 XPU 的 GPU 本地分配和索引接口，拒绝把 SDNN 缓冲区当作指针。

**原因与影响**　`tle_supported.py`　XPU 的 tle.dsa 未导出 local 和 local_ptr。指定 scope=tle.dsa.local 的内核无法编译。

**验证**　主机和设备共 19/42 → 42/42，其中 19 项检查设备读写。

只改 XPU 的本地指针接口。#1111 针对 Ascend，不能据此关闭。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>验证步骤</summary>

23 项编译、接口及错误诊断检查，19 项实机读写。新接口覆盖 FP32、FP16、BF16、INT32 各两种列宽，逐元素比较输出。

解压 `U16-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_xpu_dsa_local_ptr.py
```

</details>
