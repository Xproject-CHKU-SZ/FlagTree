# U19 · Sigmoid 默认优化与回退

FlagTree-official c85deb785 · P800 KL3 · 2026-12-12

[返回审核表](审核.html#U19) · [初版分块](U19-tune.html) · [原生机器码](U19.html)

本地对连续 FP32 sigmoid 和 SiLU 默认启用。原始 419 万元素用例含 JIT 调用，从 91.21 降至 65.49 µs，耗时减少 28.2%，同轮 eager 为 60.15 µs。双缓冲每次预读一块，每核 256 或 512 个数，保留小网格和尾块回退。预编译连发均摊 76.84→50.89 µs。纯事件也能重现设备同步等待，底层原因待查。

![FP32 激活的调度与耗时](U19-default.svg)

## 01　按原始问题复测

[后续定位 · JIT 为什么仍慢于 eager](U19-JIT.html)

在 P800 上使用同一份 U19 输入、核函数和计时脚本。每轮先预热，再交替运行 16 对。表中取五轮中位数的中位数，包含 JIT 缓存查找和发射。三份构建的原例最大绝对误差均为 0。

| 构建 | 原例 µs | 同轮 eager µs | 主机计时开启 µs | 主机计时关闭 µs |
| --- | --- | --- | --- | --- |
| [原生 c85deb785](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitStock/data.json) | 91.212 | 59.991 | — | 92.811 |
| [官方源码加通用补丁](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitAuto/data.json) | 65.486 | 60.146 | 76.463 | 102.441 |
| [当前工作区加通用补丁](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitLoc/data.json) | 64.205 | 58.512 | 76.113 | 102.700 |

主机对照采用 101 组随机交错、每次调用后同步。原例与主机结果分列。预编译句柄的单次设备计时为 86.518 → 60.881 µs，同轮预分配 eager 为 62.603 µs。保留 JIT 调用时仍有差距，尚未拆分全部 Python 与驱动开销。

[原始探针](../../../work/2026-12-12/official-issue-pr/inputs/U19/case.py) · [复跑脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/jit_check.py) · [首轮机器码](U19.html) · [首版分块与段数](U19-tune.html)

## 02　慢在哪里，为什么选双缓冲

原始 BLOCK 为 8192，每个程序分给 64 个核，每核只有 128 个 FP32 值。读取 512 B 后立即等待。原向量调用先把输入落到本地临时区，再把计算结果装回向量。每组 16 个数引入两次本地栅栏。原循环的 19 次本地栅栏中有 16 次来自这些转换。

通用优化先在 TTIR 核对程序编号、连续地址、读写掩码、类型和算式。LoopGrid 保留旧循环，按运行时长度、网格与指针范围分流。新循环直接在本地缓冲上展开 16 路浮点计算，保留 exp.f.rn 与 div.f.rn。读下块时计算当前块，写回完成才复用该槽。

| 实发二进制 | 关键位置 | 作用 |
| --- | --- | --- |
| 原始 sigmoid | 0x150 → 0xCC4 | 读后等待，128 个数后写回 |
| 双缓冲入口 | 0x204 → 0x208 | 首块读入后等待 |
| 稳定迭代 | 0x258 → 0x3EC | 预读下一块，内层 16 次 exp、16 次 div，无本地栅栏 |
| 回写与切换 | 0x420 → 0x43C → 0x444 | 等待、写回、确认再切换 |
| 保留的原循环 | 0x4CC → 0x1050 | 条件不满足时回退 |

快路径和回退共存。最终镜像包含原循环和末块处理，不能把全镜像的静态栅栏条数直接当作热循环的执行次数。原例栈帧由 1600 B 增至 5760 B，实测 12 份样例的最大栈帧为 6144 B。

[原始 LLVM](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/base.ll) · [优化 LLVM](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/default.ll) · [优化汇编](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/default.s) · [原始反汇编](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u19probe0c-base.dis) · [优化反汇编](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u19probe0c-default.dis) · [实际二进制](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/default.xpubin) · [机器码核对](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u19probe0c-isa.json)

### 段数实验

| 实际缓冲数 | 每核元素 | 预读块数 | 单次 µs | 连发均摊 µs |
| --- | --- | --- | --- | --- |
| 1 | 512 | 0 | 64.862 | 57.102 |
| 2 | 256 | 1 | 60.619 | 52.853 |
| 2 | 512 | 1 | 58.361 | 50.433 |
| 3 | 512 | 1 | 58.458 | 50.569 |
| 3 | 512 | 2 | 58.869 | 50.982 |
| 4 | 256 | 3 | 60.554 | 52.767 |

以上为初版独立变量实验。原生 num_stages 单独从 1 调至 4，所测同一缓冲配置的二进制相同。实际增加到三缓冲后，栈帧升到 7808 B，未观察到稳定收益。四缓冲需缩到 256 个数。最终版本保留两槽，各 2048 B，最多只有一次未完成的预读。

### 选择与边界

适用 KL3 的 64 核一维连续 FP32，每程序 BLOCK 是 1024 至 65536 的二次幂。识别 tl.sigmoid、等价倒数和 x 乘 sigmoid 的两种顺序。支持输入输出参数互换，及读写同用 i < n 的有界形式。保持 x / (1 + exp(-x)) 的原有舍入顺序。

每核优先选 512 个数。若不足两个完整的宽块调度轮次，则回退。仅能凑齐 256 宽块时选 256。六轮以内若最后一轮活跃簇不超过一半，也选 256 以减少空闲。12 簇测试中，宽块路径的起点是 786432 个数。该规则根据网格计算，不读取模型名或具体输入值。

掩码截断、非整块、指针重叠、多维网格、非连续地址、显式缓冲限制及不匹配算式使用原路径。SDNN 和 TLE 不参与。本地已有 DMA 调度只在默认模式下允许进入新路径，已排好的流水不会被再次调度。

## 03　分别检查核时间和主机时间

| 4,194,304 个数 | 原路径 µs | 新路径 µs | 减少 | 51 对中更快 |
| --- | --- | --- | --- | --- |
| sigmoid | 76.844 | 50.891 | 33.8% | 51 |
| 带掩码 sigmoid | 98.467 | 51.090 | 48.1% | 51 |
| SiLU | 75.121 | 61.207 | 18.5% | 51 |
| 带掩码 SiLU | 99.447 | 61.371 | 38.3% | 51 |

表中每组连续调用 8 次，使用预编译句柄，记录事件总时间后除以 8。首轮同卡 eager_out 为 50.844 µs，手调 BLOCK 32768 和 2048 B 为 58.701 µs。设备事件和主机墙钟分别复测，同一轮次的对照参与配对。

| 预编译均摊 | 原路径 µs | 新路径 µs | eager_out µs | 最小收益 | 最大回退开销 |
| --- | --- | --- | --- | --- | --- |
| [官方补丁，事件 1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfD1/data.json) | 76.844 | 50.891 | 50.844 | 6.0% | 1.9% |
| [官方补丁，事件 2](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfD2/data.json) | 75.521 | 50.280 | 50.134 | 5.7% | 2.0% |
| [官方补丁，主机](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfH0/data.json) | 77.029 | 51.108 | 50.720 | 5.3% | 1.9% |
| [工作区，主机](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19loc5perf/data.json) | 76.885 | 50.907 | 50.218 | 6.3% | 2.8% |

每轮测试 19 种长度，4194304 个数时取 51 组，其余取 31 组。最小收益来自 15 种满足条件的长度和 4 种表达式，最大回退开销来自其余 4 种长度。两次设备计时中的第二次排除了 2 组包含越界时间的配对并重新补齐。

官方补丁另测 7 种 BLOCK、1048576 和 4194304 两种长度、4 种表达式、单发和 8 次连发。每项为 21 对主机计时，全部 112 项中位数改善，幅度 7.3% 至 81.9%。

工作区补丁另测 7 种 BLOCK、1048576 和 4194304 两种长度、4 种表达式、单发和 8 次连发。每项为 21 对主机计时，全部 112 项中位数改善，幅度 6.8% 至 80.8%。

[官方分块原始值](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19blocksSig/data.json) · [工作区分块原始值](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19blocksLoc/data.json) · [逐对核验结果](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/default-verified.json)

## 04　正确性与回退验证

同一 FP32 输入，分别与 P800 上关闭优化的结果和设备 eager 的 sigmoid、x 乘 sigmoid 比较。两台卡各 104 组、132448318 个有效元素，三方输出 SHA-256 逐组相同。覆盖 7 种 BLOCK、特殊浮点值、非整尾块、6 组原地、12 组偏移地址，输入和输出保护区无异常。

第一台卡在 82 组后因测试断言中断。长度 1 被前端特化，动态掩码消失，正确行为是回退。修正后单独补完 22 组。第二台完整重跑全部 104 组。更早一次探针把带掩码 SiLU 与 sigmoid 比较，修正参考值后的 12 组对照在两个构建都通过。旧失败不计作通过。

每个构建各完成 54 项 LLVM 选择核对，另有 2 个直接传入半精度的样例在前端按预期拒绝。开关、流水和显式选项分别通过 18 和 24 项编译检查。官方补丁在两台卡各通过 43 项 pytest，工作区也通过 43 项。范围止于算子和编译测试，未改整模成绩。

[82 组及断言](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkA/run.log.zst) · [补测 22 组](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkTail/data.json) · [完整 104 组](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkB/data.json) · [旧参考值错误](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0b/data.json) · [修正后选择检查](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/data.json) · [官方识别](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/sig3-checked-plans.json) · [工作区识别](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/loc5-checked-plans.json) · [回归脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/test_dense_activation.py)

## 05　把同步等待与计算拆开验证

初版三次混跑缺少完整回执。补上逐阶段记录后，初版第 24989 组、通用候选第 59344 组都在结束事件已返回后停在 torch.cuda.synchronize。初版四个候选分别逐次同步 40960 次，均完成。最后打印的核名只能定位等待位置。

最小对照没有调用 Triton 或任何计算核，只记录一对 torch 事件并做设备同步。第 10303、14663 组分别报告 104358728、−104358840 ms，主机只经过 0.029617、0.033506 ms。第 18595 组停在同一同步调用直到超时。同卡去掉事件后 180000 次同步完成，另一台卡也完成 180000 次。

因此无需新流水即可触发等待。该证据不能确定每次超时都由相同原因导致，尚未定位到运行时内部。无效读数沿用 F41 记录。测试侧核对主机时间并剔除整组异常配对，生产代码不添加计时、超时重试或事件。

| 长跑场景 | 设备事件 | 分组数 | 调用数 | 结果 |
| --- | --- | --- | --- | --- |
| [旧对照，原生两份二进制](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19stock0/receipt.json) | 有 | 61,824 | 278,208 | 完成 |
| [旧候选混合](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19noev/receipt.json) | 无 | 57,960 | 260,820 | 完成 |
| [新路径，复用原顺序](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoNoEv/receipt.json) | 无 | 100,464 | 452,088 | 完成 |
| [另一台，混合开关](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19auto3b/receipt.json) | 无 | 92,736 | 417,312 | 完成 |
| [工作区，混合开关](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoLoc/receipt.json) | 无 | 77,280 | 347,760 | 完成 |

新路径第一轮无事件长跑使用与超时轮一致的 27 份二进制、随机顺序、单发和 8 次连发计划。三轮无事件共 1217160 次调用，含 eager 和显式关闭的对照。每轮核对全部缓冲的输出及两侧保护区。

[旧候选等待](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19diagB/run.log.zst) · [通用候选等待](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoA/run.log.zst) · [纯事件脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19ev0/event_control.py) · [纯事件异常](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19ev0/data.json) · [纯事件等待栈](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19ev0/run.log.zst) · [无事件复测](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19sync0/data.json) · [逐次同步](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19unit3/data.json) · [混跑对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoNoEv/data.json)

## 06　审核、回退和运行版本

当前工作区源码默认开启。要关闭单次编译的选择，可传 dense_activation=False。要按进程关闭，在导入 Triton 前设置 TRITONXPU_DENSE_ACTIVATION=0。保留原始 JIT 缓存与持久缓存的选项区分。

官方对照来自未改动的 c85deb785，通用补丁为单独增量。工作区版本取自 feaf3f969 叠加原有未提交改动，按文件哈希核对。两份补丁分别对应这两棵源码，均含回归用例。首版 U19-sigmoid-grid.patch 仅作历史对照。未修改官方检出、安装包或设备全局环境。使用新源码需要重建 XPU 编译器和设备库。

工作区已有的 SDNN 二进制引用旧的 ValueRange& 接口，未改动的工作区基线也有两个未解析符号。工作区隔离包另链接两个兼容重载，独立保留适配源码。原生官方对照与官方补丁均无此适配。本轮没有验证 SDNN 路径。工作区运行回执中的 revision 字段沿用基础运行目录的官方哈希，实际编译器以 modules、工作区源码清单和 loc5 构建记录为准。

[官方提交增量](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/U19-default.patch) · [当前工作区增量](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/U19-workspace.patch) · [校验结果](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/default-verified.json) · [源码 SHA-256](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/default-sources.json) · [实测版本与写入检查](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/enable-checked.log.zst) · [隔离包接口适配](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/workspace_sdnn_compat.cpp) · [工作区构建](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/build-loc5.log.zst) · [原接口错误](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19locprobe/run.log.zst) · [签名核对脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/default_eval.py) · [原生数据](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/metrics.json)

| 回执 | 构建 | 卡号 | 进程结果 | 用时 s |
| --- | --- | --- | --- | --- |
| [u19probe0c](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19probe0c/receipt.json) | sig3 | 4 | 完成 | 11.805 |
| [u19loc5probe](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19loc5probe/receipt.json) | loc5 | 4 | 完成 | 12.175 |
| [u19perfD1](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfD1/receipt.json) | sig3 | 4 | 完成 | 15.445 |
| [u19perfD2](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfD2/receipt.json) | sig3 | 4 | 完成 | 14.067 |
| [u19perfH0](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19perfH0/receipt.json) | sig3 | 4 | 完成 | 14.095 |
| [u19loc5perf](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19loc5perf/receipt.json) | loc5 | 4 | 完成 | 14.177 |
| [u19diagB](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19diagB/receipt.json) | sig2 | 6 | 超时 | 73.177 |
| [u19autoA](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoA/receipt.json) | sig3 | 4 | 超时 | 147.542 |
| [u19ev0](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19ev0/receipt.json) | 原生 | 4 | 超时 | 65.237 |
| [u19stock0](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19stock0/receipt.json) | sig2 | 4 | 完成 | 31.687 |
| [u19noev](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19noev/receipt.json) | sig2 | 6 | 完成 | 24.229 |
| [u19autoNoEv](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoNoEv/receipt.json) | sig3 | 4 | 完成 | 50.71 |
| [u19auto3b](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19auto3b/receipt.json) | sig3 | 6 | 完成 | 54.077 |
| [u19unit3](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19unit3/receipt.json) | sig2 | 6 | 完成 | 15.812 |
| [u19checkA](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkA/receipt.json) | sig3 | 4 | 测试断言 | 75.852 |
| [u19checkTail](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkTail/receipt.json) | sig3 | 4 | 完成 | 25.942 |
| [u19checkB](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19checkB/receipt.json) | sig3 | 6 | 完成 | 98.225 |
| [u19syncOnly](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19syncOnly/receipt.json) | 原生 | 6 | 完成 | 2.59 |
| [u19sync0](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19sync0/receipt.json) | 原生 | 4 | 完成 | 2.621 |
| [u19pytest3](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pytest3/receipt.json) | sig3 | 4 | 完成 | 30.173 |
| [u19pytest3b](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pytest3b/receipt.json) | sig3 | 6 | 完成 | 30.289 |
| [u19pytest5](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19pytest5/receipt.json) | loc5 | 4 | 完成 | 30.716 |
| [u19jitStock](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitStock/receipt.json) | 原生 | 4 | 完成 | 3.831 |
| [u19jitAuto](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitAuto/receipt.json) | sig3 | 4 | 完成 | 4.334 |
| [u19jitLoc](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19jitLoc/receipt.json) | loc5 | 4 | 完成 | 4.365 |
| [u19blocksSig](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19blocksSig/receipt.json) | sig3 | 6 | 完成 | 31.324 |
| [u19blocksLoc](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19blocksLoc/receipt.json) | loc5 | 4 | 完成 | 32.476 |
| [u19autoLoc](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/runs/u19autoLoc/receipt.json) | loc5 | 4 | 完成 | 46.793 |
