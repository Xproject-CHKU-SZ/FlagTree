# [BACKEND] Lower in-kernel tensor descriptors for XPU TLE DMA

> PR 待复核，暂缓提交。离线探针 1/1。缺可采信完整套件。待核内描述符构造与实际复制。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U13/receipt.json)

**修改**　转换描述符基址，让 DMA 保留范围、行距和偏移。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　XPU 转 LLVM 时漏掉了内核创建的张量描述符。带行距和列偏移的 BF16 复制无法编译。

**原稿验证记录**　原版编译失败。修订版 15 × 128 项均正确，区域外哨兵未改变。

连续二维 BF16 全局指针的暂存路径也依赖这项转换。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[U13](../evidence/U13.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U13.patch`。

[应用清单](../series/U13.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U13.patch](../patches/U13.patch) SHA-256 `04bba1b8a688b09249d09aa109cf5b923752712aaaddc8d0576995d5c421e24c`

</details>
