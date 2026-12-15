# [XPU] P800 上显式传入 SM86 兼容目标会选择不存在的 xpu86

> 问题与修订分开处理。关联 PR 待复核。显式目标编译和 MiniLM 输出不能覆盖默认后端选路，待 SM86 兼容参数实机验证。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U12/receipt.json)

**错误定位**　`compiler.py`　P800 后端把 SM86 兼容参数当作真实 XPU 架构号。

**影响**　LLVM 找不到 xpu86，内核无法编译。

**修复建议**　确认当前设备是 KL3 后，采用驱动返回的目标。

**对照结果**　两种入口均解析为 KL3，求和均为 561。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[U12](../evidence/U12.json)　·　[分项记录](../results.csv)

</details>
