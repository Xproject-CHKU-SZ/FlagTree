# [BACKEND] Cache XPU callable grids by their resolved dimensions

**修改**　绑定参数后只求值一次，按实际网格维度缓存和发射。

**原因与影响**　`jit.py`　JIT 在求值前用 grid 回调对象作为缓存键。新回调即使返回同一网格，也会触发重复编译。

**验证**　预热 8 次，缓存项从 5 个降到 1 个。回归 0/6 → 6/6。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
python -m pytest -q test_xpu_callable_grid_cache.py
```

</details>
