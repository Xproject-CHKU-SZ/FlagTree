# [XPU] 导入的等宽张量位转换被拒绝

> 关联 PR 待复核。取负位型 24/24、指数范围 18/18，补丁自带正负零常量 0/12，JIT 缓存键混用正负零。F24 后的 rounding 仍有失败。 [逐 PR 回执](../evidence/pr-verification/words/receipt.json) 下文旧版和组合数据仅供对照。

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

本补丁自带的 test_xpu_signed_constant.py 还需单列执行。在本树上 12 项均失败。
