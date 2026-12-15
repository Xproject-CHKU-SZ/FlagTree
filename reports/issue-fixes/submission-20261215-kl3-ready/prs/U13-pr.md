# [BACKEND] Lower in-kernel tensor descriptors for XPU TLE DMA

**修改**　转换描述符基址，让 DMA 保留范围、行距和偏移。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　XPU 转 LLVM 时漏掉了内核创建的张量描述符。带行距和列偏移的 BF16 复制无法编译。

**历史对照**　原版编译失败。修订版 15 × 128 项均正确，区域外哨兵未改变。

连续二维 BF16 全局指针的暂存路径也依赖这项转换。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U13.patch`。源码树为 `25d142afb64143d6a7ed10a1795208336236495d`。

核内描述符带行距及列偏移的 BF16 复制和哨兵检查通过。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

</details>
