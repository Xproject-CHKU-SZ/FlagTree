# [XPU] 返回相同启动网格的新回调会重复创建编译缓存

> 官方独立验证通过。网格回归 6/6，8 次预热缓存均为 1 项，25 次含主机同步的发射中位 37.77 µs。与 U33 内容重叠，提交时择一。 补丁内新增的回调复用测试也通过。 [逐 PR 回执](../evidence/pr-verification/D03/receipt.json) 下文旧版和组合数据仅供对照。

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
