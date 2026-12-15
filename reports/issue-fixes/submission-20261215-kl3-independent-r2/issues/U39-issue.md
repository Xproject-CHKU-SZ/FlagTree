# [XPU] 逐元素取负丢失零符号

> 关联 PR 待复核。取负位型 24/24、指数范围 18/18，补丁自带正负零常量 0/12，JIT 缓存键混用正负零。F24 后的 rounding 仍有失败。 [逐 PR 回执](../evidence/pr-verification/words/receipt.json) 下文旧版和组合数据仅供对照。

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

本补丁自带的 test_xpu_signed_constant.py 还需单列执行。在本树上 12 项均失败。
