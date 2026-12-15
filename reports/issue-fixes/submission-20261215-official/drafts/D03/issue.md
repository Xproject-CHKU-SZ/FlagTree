### 问题定位
JIT 在求值前用 grid 回调对象建立缓存键。

### 错误后果
新回调即使返回相同网格，也会重复创建缓存项。

### 如何解决
建议绑定参数后只求值一次，按网格维度缓存和发射。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。8 次预热的缓存项数从 5 降至 1，缓存与发射回归 0/6 → 6/6。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `D03-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
python -m pytest -q test_xpu_callable_grid_cache.py
```

</details>
