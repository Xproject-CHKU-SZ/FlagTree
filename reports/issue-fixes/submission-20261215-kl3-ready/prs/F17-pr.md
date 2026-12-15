# [BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path

关联 #1248，仅处理 exp2 的底数问题。

**修改**　改为 exp(x × ln 2)，保留以 2 为底的语义。

**原因与影响**　`LegalizeExternEW.cpp`　cluster 路径把 FP32 的 exp2 编译成自然指数。输入 3 得到 20.085537，正确值是 8。

**历史对照**　输入 [1, 3] 改动后得到 [2, 8]。块长 256、8192 的回归从 0/2 变为 2/2。

解包失败仍需单独核查。已有 #1643 时使用兼容增量。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `F17.patch`。源码树为 `5602fe86d1fe1f3a9cdf6b41f67d53c1eb56b1e5`。

两档块宽 2/2，另核原始 8192 元素底数样例通过。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `F17-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
python3 -m pytest -q test_xpu_exp2.py
```

</details>
