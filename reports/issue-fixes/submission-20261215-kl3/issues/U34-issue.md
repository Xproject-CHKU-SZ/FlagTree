# [XPU] 网格代理复用过期的核

**错误定位**　`jit.py`　代理私有缓存绕过设备缓存和后加的预钩子。

**影响**　清空缓存或安装钩子后仍执行旧核。

**修复建议**　去掉私有核表，每次读取当前设备缓存和预钩子。

**对照结果**　主机键值与钩子 0/44 → 44/44，含网格与实际发射的整组 71/98 → 98/98。

独立版包含等价网格缓存修正。已有该改动的 19 项组合版使用适配增量。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>复现步骤</summary>

解压 `U33-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_xpu_jit_identity.py test_xpu_jit_launch.py
```

</details>
