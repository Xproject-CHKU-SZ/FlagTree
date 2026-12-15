**修改**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**原因**　cluster 路径把 FP32 的 exp2 编译成自然指数（`LegalizeExternEW.cpp`）。输入 3 得到 20.085537，正确值是 8。

沿用 #1248，解包错误另查。已有 #1643 时只选兼容补丁。

**验证**　块长 256 和 8192 均通过。仅处理 #1248 的底数错误。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
python -m pytest -q test_xpu_exp2.py
```

</details>
