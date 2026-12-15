# [XPU] 逐元素取负丢失零符号

> 问题与修订分开处理。关联 PR 待复核。待按前置顺序验证取负、位型与掩码的设备结果。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/words/receipt.json)

**错误定位**　`semantic.py`　用正零减输入，在标量与向量路径得到不同的零符号。

**影响**　改变分块可能改变浮点输出的符号位。

**修复建议**　cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。

**对照结果**　设备取负位型 7/24 → 24/24。

以 #1643 为前置，复测使用同批类型与存储组合版。 在描述符补丁后应用，已含负零常量修正。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `words-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
```

**验证依据**　[U39](../evidence/U39.json)　·　[分项记录](../results.csv)

</details>
