# [BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering

**修改**　计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　生成标量地址时丢失了当前流水缓冲区的地址空间。每核 32 字节、三级流水的 FP32 归约编译失败。

**验证**　配置通过数 5/6 → 6/6，每种配置的 64 个行和均正确。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
