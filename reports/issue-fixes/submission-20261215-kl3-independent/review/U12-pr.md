# [BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU

> PR 待复核，暂缓提交。离线探针 2/2。缺可采信完整套件。显式目标编译和 MiniLM 输出不能覆盖默认后端选路，待 SM86 兼容参数实机验证。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U12/receipt.json)

**修改**　确认当前设备是 KL3 后，采用驱动返回的目标。

**原因与影响**　`compiler.py`　P800 后端把 SM86 兼容参数当作真实 XPU 架构号。LLVM 找不到 xpu86，内核无法编译。

**原稿验证记录**　两种入口均解析为 KL3，求和均为 561。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U12-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[U12](../evidence/U12.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U12.patch`。

[应用清单](../series/U12.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U12.patch](../patches/U12.patch) SHA-256 `754967a2df3866fe2fecec14732a0c1ae4472e1fe4b1ed5369901408e40dabe9`

</details>
