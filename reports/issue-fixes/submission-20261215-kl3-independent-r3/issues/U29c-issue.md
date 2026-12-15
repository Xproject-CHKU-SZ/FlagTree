# [XPU SDNN] 归一化内核无法链接 math_rsqrt，替换表达式后仍有错值

> 关联 PR 通过。完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 [R3 回执](../evidence/dependencies/claims/sdnn/receipt.json)

**错误定位**　`device/CMakeLists.txt · SDNNRowContracts.cpp`　设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。

**影响**　原式无法链接，改写成 1/sqrt 后仍有数值错误。

**修复建议**　打包与 SDNN 目标匹配的 xpu3s 位码，再统一行缓冲布局与逐行广播。

**对照结果**　原版缺少 math_rsqrt，改写成 1/sqrt 仍有 456,251 项超差。仅更新位码后原式超差 456,257 项。补齐行处理后，原式、改写式及 cluster 对照均为 0，原式最大绝对误差 2.38e-06。适配 #1643 后 3 组均无超差。

链接修正和行处理增量可按顺序评审。合并包已包含两者。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

**验证依据**　[U29c](../evidence/U29c.json)　·　[分项记录](../results.csv)

</details>
