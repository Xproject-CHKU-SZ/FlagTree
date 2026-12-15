# [XPU SDNN] 相同输入的多行仿射 LayerNorm 与 eager FP32 严重偏离

> 问题与修订分开处理。关联 PR 待复核。本次 34/36，BF16 行契约 3×1 和 3×16 失败。旧 affine 30/45，位码不匹配。修正后须复测行缓冲、事件与整数 DMA。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/sdnn/receipt.json)

**错误定位**　`SDNNRowContracts.cpp · 行缓冲布局`　归约结果紧密存放，下游却按固定行距取数。

**影响**　多行仿射归一化可能误用首行分母。

**修复建议**　在 SDNN 缓冲化之后统一紧密归约与按行填充的存储布局，逐行读取正确分母。

**对照结果**　多行 LayerNorm 最大绝对误差为原版 11.8004，仅更新位码 11.8004，补齐行处理后 1.90735e-06。cluster 对照 1.90735e-06。适配 #1643 后为 1.90735e-06。

独立行修订还有两个 BF16 编译用例失败，见适配 #1643 的复测。未运行整模任务。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

**验证依据**　[U06](../evidence/U06.json)　·　[分项记录](../results.csv)

</details>
