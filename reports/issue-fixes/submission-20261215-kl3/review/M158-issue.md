# [XPU] 掩码平均池化在 128 行分块下出错

**错误定位**　`KL3 · 双归约`　非整块序列下，128 行的掩码双归约与参考不一致，底层原因待查。

**影响**　FP32 掩码池化可能无报错返回错值。

**修复建议**　F06 对已验证的 384 列输入选择 32 行分块，保留原 128 行反例。

**对照结果**　分块 32 和 128，8、13、16、18 行逐项核对两次求和及保护区。原版 8/8，P72 8/8。合成例未复现历史故障。

使用 16×序列长度×384 的独立合成输入。带 reshape 的变体先在布局转换失败，属于另一问题。原始 F06 图尚需单独复测，保留本地草稿。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立合成输入

<details>
<summary>复现步骤</summary>

解压 `pool-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_pool_without_reshape.py
python3 -m pytest -q test_masked_pool.py
```

</details>
