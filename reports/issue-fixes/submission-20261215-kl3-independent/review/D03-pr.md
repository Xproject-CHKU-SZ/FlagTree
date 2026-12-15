# [BACKEND] Cache XPU callable grids by their resolved dimensions

> PR 待复核，暂缓提交。离线探针 1/1。缺可采信完整套件。待 callable grid 缓存、真实发射及性能。U33 包含同类改动，避免重复提交。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/D03/receipt.json)

**修改**　绑定参数后只求值一次，按实际网格维度缓存和发射。

**原因与影响**　`jit.py`　JIT 在求值前用 grid 回调对象作为缓存键。新回调即使返回同一网格，也会触发重复编译。

**原稿验证记录**　预热 8 次，缓存项从 5 个降到 1 个。回归 0/6 → 6/6。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
python3 -m pytest -q test_xpu_callable_grid_cache.py
```

**验证依据**　[D03](../evidence/D03.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `D03.patch`。

[应用清单](../series/D03.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [D03.patch](../patches/D03.patch) SHA-256 `b99e10ae56d9450ebcc7559ec678b0ddfb9993496be281b4cdf3738c9abc482a`

</details>
