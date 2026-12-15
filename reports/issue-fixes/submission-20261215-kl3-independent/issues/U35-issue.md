# [XPU] 预编译回调访问缺失选项

> 问题与修订分开处理。关联 PR 待复核。原发射回执 98/98，输入和 launcher 对应，但现版驱动生成的执行正文哈希与旧请求不同。需找回原正文或重测。独立 sign 2/12 另归 U37。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U33/receipt.json)

**错误定位**　`jit.py`　回调直接读取后端未提供的合作网格字段。

**影响**　首次编译或切换调试参数触发 AttributeError。

**修复建议**　缺少合作网格选项时按关闭处理，使用真实参数签名。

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

**验证依据**　[U35](../evidence/U35.json)　·　[分项记录](../results.csv)

</details>
