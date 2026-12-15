### 问题定位
XPU 转 LLVM 时漏掉核内创建的张量描述符。

### 错误后果
带行距和列偏移的 BF16 复制无法编译。

### 如何解决
建议转换描述符基址，DMA 保留范围、行距与偏移。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。原版编译失败。组合版复制的 15×128 个元素逐项一致，区域外哨兵完好。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U13-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
