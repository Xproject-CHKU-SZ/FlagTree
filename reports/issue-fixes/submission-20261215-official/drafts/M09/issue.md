### 问题定位
缓存和 ELF 转换都使用完整内核名作为文件名。

### 错误后果
长入口名超过文件名限制，编译或发射失败。

### 如何解决
建议超长符号改用短前缀与 SHA-256 摘要，元数据保留原名。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。三种内核名编译并发射 1/3 → 3/3。每个内核的 128 个输出均正确。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M09-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

</details>
