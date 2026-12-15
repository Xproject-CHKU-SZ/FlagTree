# [BACKEND] Preserve masks and fallback values on private-LM loads

> 官方独立验证通过。私有 LM 掩码加载、回填和原行和回归 13/13。 [逐 PR 回执](../evidence/pr-verification/U26b/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　随指针同步转换掩码和回填值，逐元素保留条件选择。

**原因与影响**　`TLECoreTiling.cpp`　本地指针变换布局时，掩码和回填值仍保留旧布局。编译可能失败，或在无效位置返回错误值。

**历史对照**　掩码读取 0/13 → 13/13，原例 8 种配置均无错行。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

**验证依据**　[U26b](../evidence/U26b.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U26b.patch`。

[应用清单](../series/U26b.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U26b.patch](../patches/U26b.patch) SHA-256 `5acf31ab4144613819ae42602af7328618dc214b55ffe1ff03cdef1956745e7e`

</details>
