# [XPU] 导入的等宽张量位转换被拒绝

> 关联 PR 通过。F24 → U38-after-rounding，正负零另需 jit-after-typed。 U38 短序列 40/40。加 words 后正负零 0/12。 words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 [R3 回执](../evidence/dependencies/claims/words/receipt.json)

**错误定位**　`KL3Elementwise.cpp`　导入的 arith.bitcast 未进入后端已支持的位转换路径。

**影响**　含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**修复建议**　同形、同布局、等位宽时规范化为 tt.bitcast。

**对照结果**　位重解释编译 0/6 → 6/6。

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达[相同终点](../series/words-last.series)，只计一次实卡回执。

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
