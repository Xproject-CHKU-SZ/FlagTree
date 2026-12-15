# [BACKEND] Preserve masks and fallback values on private-LM loads

**修改**　随指针同步转换掩码和回填值，逐元素保留条件选择。

**原因与影响**　`TLECoreTiling.cpp`　本地指针变换布局时，掩码和回填值仍保留旧布局。编译可能失败，或在无效位置返回错误值。

**历史对照**　掩码读取 0/13 → 13/13，原例 8 种配置均无错行。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U26b.patch`。源码树为 `7702001542611c01b70aa7d860fe02782af8aa14`。

私有 LM 掩码加载、回填和原行和回归 13/13。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26b-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_masked_local_load.py test_archived_row_sum.py
```

</details>
