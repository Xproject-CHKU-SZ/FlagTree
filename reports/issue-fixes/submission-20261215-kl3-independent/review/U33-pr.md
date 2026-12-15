# [XPU] 修正 JIT 网格代理的绑定、缓存与钩子

> PR 待复核，暂缓提交。suite1 主机 JIT 44/44。launch 98/98。原发射回执 98/98，输入和 launcher 对应，但现版驱动生成的执行正文哈希与旧请求不同。需找回原正文或重测。独立 sign 2/12 另归 U37。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U33/receipt.json)

**修改**

- 只缓存调用入口，每轮重查流、钩子、设备缓存和全局变量。
- 去掉私有核表，每次读取当前设备缓存和预钩子。
- 缺少合作网格选项时按关闭处理，使用真实参数签名。
- 区分类型和浮点表示，按同一规则编码嵌套常量。

**问题与影响**

- `jit.py`　显式关键字绕开固定网格的快速入口。相同内核每次调用重复解析参数。
- `jit.py`　代理私有缓存绕过设备缓存和后加的预钩子。清空缓存或安装钩子后仍执行旧核。
- `jit.py`　回调直接读取后端未提供的合作网格字段。首次编译或切换调试参数触发 AttributeError。
- `jit.py`　二级查找把相等的不同类型常量及正负零视作同一参数。编译期分支不同的调用会复用错误内核。

**原稿验证记录**　主机键值与钩子 0/44 → 44/44，含网格与实际发射的整组 71/98 → 98/98。

独立版已含等价网格修订。已有 19 项组合时使用 U33-on-19.patch。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁

<details>
<summary>验证步骤</summary>

解压 `U33-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_callable_grid_cache.py test_xpu_jit_identity.py test_xpu_jit_launch.py
```

**验证依据**　[U33](../evidence/U33.json)、[U34](../evidence/U34.json)、[U35](../evidence/U35.json)、[U36](../evidence/U36.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U33.patch`。

[应用清单](../series/U33.series)　·　[原稿对照顺序](../series/U33.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U33.patch](../patches/U33.patch) SHA-256 `40b7f60a84c3225ef9929ed952f8fd35ad5a877de3c750ee7ff3c1791ce5da55`

</details>
