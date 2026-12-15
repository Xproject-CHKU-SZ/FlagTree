# [XPU] 匹配 SDNN 位码并统一行缓冲区的布局与同步

> 关联 PR 通过。完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 [R3 回执](../evidence/dependencies/claims/sdnn/receipt.json)
| 验收项 | 核对记录 |
|---|---|
| 最小前置与配套 | 完整行契约需 F24 |
| 前置结果 | F24 负责 BF16 舍入及共享加载，设备专项 57/57。 |
| 本片贡献 | 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 |
| 组合结果 | 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 |

从官方基线 `c4133920e` 按 [F24 → rows-after-1643](../series/rows-after-1643.series) 应用。目标树 `58197745e7fd2f47ec80aa4223c694043556ea77`。

复用同树同库的行契约、事件和仿射回执。U06 最大绝对误差 1.91e−6，U29c 三种路径最多 2.39e−6。原仿射文件内 cluster 空核 3/18 单列，属于 M175 的多结果归约范围，不计为本 PR 通过。

**实测与对照**　[r3sdnn-bfrows](../evidence/dependencies/r3sdnn-bfrows/receipt.json) · [Rows24-affine](../evidence/dependencies/Rows24-affine/receipt.json) · [r3sdnn-U06](../evidence/dependencies/r3sdnn-U06/receipt.json) · [r3sdnn-U29c](../evidence/dependencies/r3sdnn-U29c/receipt.json) · [r3sdnn-integer](../evidence/dependencies/r3sdnn-integer/receipt.json) · [RowFix-rowcontract](../evidence/dependencies/RowFix-rowcontract/receipt.json) · [Rows24-rowcontract](../evidence/dependencies/Rows24-rowcontract/receipt.json) · [Rows24-events](../evidence/dependencies/Rows24-events/receipt.json) · [sdnn](../evidence/pr-verification/sdnn/receipt.json)


**修改**

- 在 SDNN 缓冲化之后统一紧密归约与按行填充的存储布局，逐行读取正确分母。
- 打包与 SDNN 目标匹配的 xpu3s 位码，再统一行缓冲布局与逐行广播。
- 仅移除可证明冗余的前向等待，保留初始和反馈事件，约束实际事件编号。
- 按基本块、核心和引擎追踪前驱，为跨引擎依赖保留同步。
- 调度后按两个 32 位字搬运，换算长度、偏移和步长，保留原字节数。

**问题与影响**

- `SDNNRowContracts.cpp · 行缓冲布局`　归约结果紧密存放，下游却按固定行距取数。多行仿射归一化可能误用首行分母。
- `device/CMakeLists.txt · SDNNRowContracts.cpp`　设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。原式无法链接，改写成 1/sqrt 后仍有数值错误。
- `SDNNRowContracts.cpp`　分块仿射归一化的事件编号超出可用范围。事件达到 64 时可能写回错误的归一化结果。
- `SDNNRowContracts.cpp`　同一核心的不同引擎发出操作时共用了错误的前驱。FP16 掩码行统计重复运行偶发整行错值。
- `SDNNRowContracts.cpp`　64 位整数未被映射到可用的传输宽度。整数复制和加法在生成 LLVM 时失败。

**历史对照**

- 多行 LayerNorm 最大绝对误差为原版 11.8004，仅更新位码 11.8004，补齐行处理后 1.90735e-06。cluster 对照 1.90735e-06。适配 #1643 后为 1.90735e-06。
- 原版缺少 math_rsqrt，改写成 1/sqrt 仍有 456,251 项超差。仅更新位码后原式超差 456,257 项。补齐行处理后，原式、改写式及 cluster 对照均为 0，原式最大绝对误差 2.38e-06。适配 #1643 后 3 组均无超差。
- 行布局编译为原版 10/24、仅更新位码 22/24、独立行修订 22/24，与 #1643 合用 24/24。仿射行测试独立版 27/27、合用版 27/27。
- 同核依赖检查 12/12，适配 #1643 后为 12/12。
- 原版整数搬运进程提前退出，缺少完整回执。行修订的整数回归 84/84。匹配依赖的累计构建 P72 为 84/84。

独立行修订仍有 2 个 BF16 编译用例失败，适配 #1643 后通过。同文件的 cluster 空核检查单列为 3/18，需配套多结果归约修订。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立链接修订和行处理组合

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

解压 `sdnn-r3-repro.zip`。完整行布局测试需合入 #1643。整数搬运只在候选环境运行。



```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py test_xpu_sdnn_event_order.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
python3 -m pytest -q test_sdnn_int_dma.py test_bf16rows.py
```

**验证依据**　[U06](../evidence/U06.json)、[U29c](../evidence/U29c.json)、[M176](../evidence/M176.json)、[M179](../evidence/M179.json)、[M190](../evidence/M190.json)　·　[分项记录](../results.csv)

**验收顺序与 SHA-256**　自身补丁为 `rows-after-1643.patch`。

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [rows-after-1643.patch](../patches/rows-after-1643.patch) SHA-256 `4a4909f488e615c5efb776b3fea43fd21966029ac2c75060a8182099cacd3b28`

</details>

[本轮完整输入](../repro/sdnn-r3-repro.zip)　使用独立缓存，取得 P800 租约且原生自检通过后，再执行对应回执的 args。
