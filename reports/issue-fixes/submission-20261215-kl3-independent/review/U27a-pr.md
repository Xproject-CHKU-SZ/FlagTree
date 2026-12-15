# [BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering

> PR 待复核，暂缓提交。离线探针 6/6。缺可采信完整套件。待流水线各阶段地址空间与行和数值。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U27a/receipt.json)

**修改**　计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　生成标量地址时丢失了当前流水缓冲区的地址空间。每核 32 字节、三级流水的 FP32 归约编译失败。

**原稿验证记录**　配置通过数 5/6 → 6/6，每种配置的 64 个行和均正确。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U27a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

**验证依据**　[U27a](../evidence/U27a.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U27a.patch`。

[应用清单](../series/U27a.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U27a.patch](../patches/U27a.patch) SHA-256 `03736930adfb124696ceee201b4ea37925359e8675f4d566a0db080498d949b5`

</details>
