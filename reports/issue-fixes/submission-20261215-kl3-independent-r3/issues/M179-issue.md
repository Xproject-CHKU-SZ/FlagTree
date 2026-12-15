# [XPU] 同核不同引擎缺少统计完成依赖

> 关联 PR 通过。完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 [R3 回执](../evidence/dependencies/claims/sdnn/receipt.json)

**错误定位**　`SDNNRowContracts.cpp`　同一核心的不同引擎发出操作时共用了错误的前驱。

**影响**　FP16 掩码行统计重复运行偶发整行错值。

**修复建议**　按基本块、核心和引擎追踪前驱，为跨引擎依赖保留同步。

**对照结果**　同核依赖检查 12/12，适配 #1643 后为 12/12。

原版没有等价的行处理接口，接口缺失不计数值失败。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>复现步骤</summary>

解压 `sdnn-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_event_order.py
```

**验证依据**　[M179](../evidence/M179.json)　·　[分项记录](../results.csv)

</details>
