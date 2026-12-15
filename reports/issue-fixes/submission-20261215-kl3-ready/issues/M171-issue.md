# [XPU] 导入的等宽张量位转换被拒绝

**错误定位**　`KL3Elementwise.cpp`　导入的 arith.bitcast 未进入后端已支持的位转换路径。

**影响**　含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**修复建议**　同形、同布局、等位宽时规范化为 tt.bitcast。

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
