# [XPU] 返回相同启动网格的新回调会重复创建编译缓存

> 问题与修订分开处理。关联 PR 待复核。待 callable grid 缓存、真实发射及性能。U33 包含同类改动，避免重复提交。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/D03/receipt.json)

**错误定位**　`jit.py`　JIT 在求值前用 grid 回调对象作为缓存键。

**影响**　新回调即使返回同一网格，也会触发重复编译。

**修复建议**　绑定参数后只求值一次，按实际网格维度缓存和发射。

**对照结果**　预热 8 次，缓存项从 5 个降到 1 个。回归 0/6 → 6/6。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
python3 -m pytest -q test_xpu_callable_grid_cache.py
```

**验证依据**　[D03](../evidence/D03.json)　·　[分项记录](../results.csv)

</details>
