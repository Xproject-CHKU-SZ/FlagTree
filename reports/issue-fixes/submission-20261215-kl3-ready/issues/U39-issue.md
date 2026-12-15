# [XPU] 逐元素取负丢失零符号

**错误定位**　`semantic.py`　用正零减输入，在标量与向量路径得到不同的零符号。

**影响**　改变分块可能改变浮点输出的符号位。

**修复建议**　cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。

**对照结果**　设备取负位型 7/24 → 24/24。

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达相同终点，只计一次实卡回执。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `words-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
```

</details>
