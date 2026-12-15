# [XPU] BF16 位重解释前被拓宽

**错误定位**　`KL3Elementwise.cpp`　将纯载荷链误判为需要提升到 FP32 的算术。

**影响**　16 位重解释失效，零和非有限值的位型可能改变。

**修复建议**　先检查使用链，对纯位搬运保留 16 位载荷和掩码。

**对照结果**　位重解释编译 0/6 → 6/6。

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达相同终点，只计一次实卡回执。

FlagTree `c4133920e` · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `words-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
```

</details>
