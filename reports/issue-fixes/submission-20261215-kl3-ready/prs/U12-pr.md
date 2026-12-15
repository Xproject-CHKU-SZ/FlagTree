# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

**修改**　确认当前设备是 KL3 后，采用驱动返回的目标。

**原因与影响**　`compiler.py`　P800 后端把 SM86 兼容参数当作真实 XPU 架构号。LLVM 找不到 xpu86，内核无法编译。

**历史对照**　两种入口均解析为 KL3，求和均为 561。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U12.patch`。源码树为 `6c9bb3697853794f488a3117e6b8ffec9a2ae89e`。

SM86 兼容参数和默认目标均解析为 KL3，两路实际发射输出均为 561。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

</details>
