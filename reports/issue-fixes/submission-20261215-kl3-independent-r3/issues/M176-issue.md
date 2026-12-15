# [XPU] 跨核同步事件编号超限

> 关联 PR 通过。完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 [R3 回执](../evidence/dependencies/claims/sdnn/receipt.json)

**错误定位**　`SDNNRowContracts.cpp`　分块仿射归一化的事件编号超出可用范围。

**影响**　事件达到 64 时可能写回错误的归一化结果。

**修复建议**　仅移除可证明冗余的前向等待，保留初始和反馈事件，约束实际事件编号。

**对照结果**　行布局编译为原版 10/24、仅更新位码 22/24、独立行修订 22/24，与 #1643 合用 24/24。仿射行测试独立版 27/27、合用版 27/27。

同文件另含 cluster 空核测试，合用版为 3/18，由独立的多结果归约修订 M175 处理。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

解压 `sdnn-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
```

**验证依据**　[M176](../evidence/M176.json)　·　[分项记录](../results.csv)

</details>
