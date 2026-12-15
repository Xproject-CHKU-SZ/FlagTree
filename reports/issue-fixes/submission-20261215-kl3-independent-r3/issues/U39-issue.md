# [XPU] 逐元素取负丢失零符号

> 关联 PR 通过。F24 → U38-after-rounding，正负零另需 jit-after-typed。 U38 短序列 40/40。加 words 后正负零 0/12。 words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 [R3 回执](../evidence/dependencies/claims/words/receipt.json)

**错误定位**　`semantic.py`　用正零减输入，在标量与向量路径得到不同的零符号。

**影响**　改变分块可能改变浮点输出的符号位。

**修复建议**　cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。

**对照结果**　设备取负位型 7/24 → 24/24。

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达[相同终点](../series/words-last.series)，只计一次实卡回执。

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
