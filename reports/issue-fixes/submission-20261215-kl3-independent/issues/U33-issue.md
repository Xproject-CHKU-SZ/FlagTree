# [XPU] 预热后关键字调用重复绑定

> 问题与修订分开处理。关联 PR 待复核。原发射回执 98/98，输入和 launcher 对应，但现版驱动生成的执行正文哈希与旧请求不同。需找回原正文或重测。独立 sign 2/12 另归 U37。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U33/receipt.json)

**错误定位**　`jit.py`　显式关键字绕开固定网格的快速入口。

**影响**　相同内核每次调用重复解析参数。

**修复建议**　只缓存调用入口，每轮重查流、钩子、设备缓存和全局变量。

**对照结果**　主机键值与钩子 0/44 → 44/44，含网格与实际发射的整组 71/98 → 98/98。

独立版已含等价网格修订。已有 19 项组合时使用 U33-on-19.patch。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>复现步骤</summary>

解压 `U33-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_xpu_jit_identity.py test_xpu_jit_launch.py
```

**验证依据**　[U33](../evidence/U33.json)　·　[分项记录](../results.csv)

</details>
