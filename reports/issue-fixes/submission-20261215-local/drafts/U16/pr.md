**修改**　复用 XPU 的 GPU 本地分配和索引接口，拒绝把 SDNN 缓冲区当作指针。

**原因**　XPU 的 tle.dsa 未导出 local 和 local_ptr（`tle_supported.py`）。指定 scope=tle.dsa.local 的内核无法编译。

#1111 讨论 Ascend，仅作关联。本补丁只修改 XPU。

**验证**　独立回归 19/42 → 42/42。含 23 项主机检查和 19 项设备读写。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 独立测试

<details>
<summary>在 P800 上复测</summary>

23 项编译、接口及错误诊断检查，19 项实机读写。新接口覆盖 FP32、FP16、BF16、INT32 各两种列宽，逐元素比较输出。

解压 `U16-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_xpu_dsa_local_ptr.py
```

</details>
