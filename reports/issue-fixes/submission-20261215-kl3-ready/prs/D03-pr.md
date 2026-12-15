# [BACKEND] Cache XPU callable grids by their resolved dimensions

**修改**　绑定参数后只求值一次，按实际网格维度缓存和发射。

**原因与影响**　`jit.py`　JIT 在求值前用 grid 回调对象作为缓存键。新回调即使返回同一网格，也会触发重复编译。

**历史对照**　预热 8 次，缓存项从 5 个降到 1 个。回归 0/6 → 6/6。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `D03.patch`。源码树为 `95c4f5ab9b41ec460bf5bcc03495da8c73fcf0b4`。

网格回归 6/6，8 次预热缓存均为 1 项，25 次含主机同步的发射中位 37.77 µs。与 U33 内容重叠，提交时择一。 补丁内新增的回调复用测试也通过。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
python3 -m pytest -q test_xpu_callable_grid_cache.py
```

</details>
