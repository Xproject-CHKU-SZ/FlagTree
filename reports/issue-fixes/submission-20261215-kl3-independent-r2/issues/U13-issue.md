# [XPU] 核内构造描述符后，带行距的 BF16 DMA 复制无法编译

> 官方独立验证通过。核内描述符带行距及列偏移的 BF16 复制和哨兵检查通过。 [逐 PR 回执](../evidence/pr-verification/U13/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`LoadStoreOpToLLVM.cpp`　XPU 转 LLVM 时漏掉了内核创建的张量描述符。

**影响**　带行距和列偏移的 BF16 复制无法编译。

**修复建议**　转换描述符基址，让 DMA 保留范围、行距和偏移。

**对照结果**　原版编译失败。修订版 15 × 128 项均正确，区域外哨兵未改变。

连续二维 BF16 全局指针的暂存路径也依赖这项转换。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[U13](../evidence/U13.json)　·　[分项记录](../results.csv)

</details>
