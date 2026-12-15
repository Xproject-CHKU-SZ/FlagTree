### 问题定位
生成标量 GEP 时丢失了流水缓冲区的地址空间。

### 错误后果
每核 32 字节、三级流水的归约无法编译。

### 如何解决
生成地址时沿用当前轮转缓冲区的 LLVM 指针类型。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。通过数 5/6 → 6/6。每种配置的 64 个行和均正确。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
