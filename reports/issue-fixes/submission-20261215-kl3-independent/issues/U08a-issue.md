# [XPU CoreTiling] 在线 Softmax 累计分母后，地址计算的布局验证失败

> 问题与修订分开处理。关联 PR 待复核。Anchor08 补丁哈希不符。待在线 Softmax 行索引设备回归。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U08a/receipt.json)

**错误定位**　`CoreTiling · tt.addptr`　循环结果丢失行索引来源，指针与偏移布局不同。

**影响**　编译在 tt.addptr 的布局检查处中止。

**修复建议**　从写回指针追踪行索引来源，使循环结果的偏移和基址采用同一布局。

**对照结果**　原版在 tt.addptr 报布局不一致。独立修订的原始 IR 通过 1/1，二维分母对照超差 0 项。

原始 IR 验证编译，二维变体验证数值。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 原始 IR 编译及 P800 二维分母对照

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

**验证依据**　[U08a](../evidence/U08a.json)　·　[分项记录](../results.csv)

</details>
