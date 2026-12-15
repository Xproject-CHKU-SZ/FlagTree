### 问题定位
cluster 路径把 FP32 exp2 编译成自然指数。

### 错误后果
输入 3 得到 20.085537，预期为 8。

### 如何解决
将 FP32 的 `exp2(x)` 转换为 `exp(x × ln 2)`。仅涉及 #1248 的底数错误，原帖中的 unpack 失败仍需另查。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。exp2(3) 从 20.085537 修正为 8。块长 256 和 8192 均通过。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
python -m pytest -q test_xpu_exp2.py
```

</details>
