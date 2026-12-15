**每核 32 字节、三级流水的 FP32 归约编译失败。**

**定位**　生成标量地址时丢失了当前流水缓冲区的地址空间（`LoadStoreOpToLLVM.cpp`）。

**修复建议**　计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。

**对照结果**　配置通过数 5/6 → 6/6，每种配置的 64 个行和均正确。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
