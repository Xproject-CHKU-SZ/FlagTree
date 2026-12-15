# [XPU] 长序列掩码池化拒绝切片

**错误定位**　`UnrollControl.cpp`　双归约遇到长序列和末维零步长的掩码，展开阶段拒绝切片。

**影响**　原融合核不能生成可执行程序。

**修复建议**　对已匹配的长序列改用两个独立求和，保留原融合核复现。

**对照结果**　分块 32 和 128，112、119、151、164 行只生成设备二进制。原版 8/8，P72 8/8。合成例未复现历史故障。

使用 16×序列长度×384 的独立合成输入。带 reshape 的变体先在布局转换失败，属于另一问题。原始 F06 图尚需单独复测，保留本地草稿。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 · 独立缩减编译用例

<details>
<summary>复现步骤</summary>

解压 `pool-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_pool_without_reshape.py
python3 -m pytest -q test_masked_pool.py
```

</details>
