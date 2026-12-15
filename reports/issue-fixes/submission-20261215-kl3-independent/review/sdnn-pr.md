# [XPU] 匹配 SDNN 位码并统一行缓冲区的布局与同步

> PR 待复核，暂缓提交。suite3 离线编译或 IR 34/36。缺可采信完整套件。本次 34/36，BF16 行契约 3×1 和 3×16 失败。旧 affine 30/45，位码不匹配。修正后须复测行缓冲、事件与整数 DMA。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/sdnn/receipt.json)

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

**原稿验证记录**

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

解压 `sdnn-repro.zip`。完整行布局测试需合入 #1643。整数搬运只在候选环境运行。



```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sdnn_rows.py test_xpu_sdnn_event_order.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k affine_row_tiles
python3 -m pytest -q test_sdnn_int_dma.py
```

**验证依据**　[U06](../evidence/U06.json)、[U29c](../evidence/U29c.json)、[M176](../evidence/M176.json)、[M179](../evidence/M179.json)、[M190](../evidence/M190.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U06-U29c.patch`。

[应用清单](../series/U06-U29c.series)　·　[原稿对照顺序](../series/rows-after-1643.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U06-U29c.patch](../patches/U06-U29c.patch) SHA-256 `378b9c1da765cd719071a845c100370f335238e72d821bf8b7a9c889c69ebd64`

</details>
