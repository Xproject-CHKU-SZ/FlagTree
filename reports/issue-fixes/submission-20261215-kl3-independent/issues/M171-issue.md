# [XPU] 导入的等宽张量位转换被拒绝

> 问题与修订分开处理。关联 PR 待复核。待按前置顺序验证取负、位型与掩码的设备结果。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/words/receipt.json)

**错误定位**　`KL3Elementwise.cpp`　导入的 arith.bitcast 未进入后端已支持的位转换路径。

**影响**　含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**修复建议**　同形、同布局、等位宽时规范化为 tt.bitcast。

**对照结果**　位重解释编译 0/6 → 6/6。

以 #1643 为前置，复测使用同批类型与存储组合版。 在描述符补丁后应用，已含负零常量修正。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `words-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
```

**验证依据**　[M171](../evidence/M171.json)　·　[分项记录](../results.csv)

</details>
