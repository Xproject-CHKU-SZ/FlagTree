**修改**　转换描述符基址，让 DMA 保留范围、行距和偏移。

**原因**　XPU 转 LLVM 时漏掉了内核创建的张量描述符（`LoadStoreOpToLLVM.cpp`）。带行距和列偏移的 BF16 复制无法编译。

U14 使用此补丁引入的描述符转换。

**验证**　原版编译失败。修订版 15 × 128 项均正确，区域外哨兵未改变。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
