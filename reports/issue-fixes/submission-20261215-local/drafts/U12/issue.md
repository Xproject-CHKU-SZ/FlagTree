**LLVM 找不到 xpu86，内核无法编译。**

**定位**　P800 后端把 SM86 兼容参数当作真实 XPU 架构号（`compiler.py`）。

**修复建议**　确认当前设备是 KL3 后，采用驱动返回的目标。

**对照结果**　两种入口均解析为 KL3，求和均为 561。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
