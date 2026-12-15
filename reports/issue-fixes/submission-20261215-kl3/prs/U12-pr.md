# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

**修改**　确认当前设备是 KL3 后，采用驱动返回的目标。

**原因与影响**　`compiler.py`　P800 后端把 SM86 兼容参数当作真实 XPU 架构号。LLVM 找不到 xpu86，内核无法编译。

**验证**　两种入口均解析为 KL3，求和均为 561。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
