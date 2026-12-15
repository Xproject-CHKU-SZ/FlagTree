# [XPU SDNN] 相同输入的多行仿射 LayerNorm 与 eager FP32 严重偏离

> 关联 PR 通过。完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 [R3 回执](../evidence/dependencies/claims/sdnn/receipt.json)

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
