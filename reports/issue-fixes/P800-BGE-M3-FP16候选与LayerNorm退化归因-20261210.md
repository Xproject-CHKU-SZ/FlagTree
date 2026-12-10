# BGE-M3 FP16 的加速比与 LayerNorm 候选覆盖

2026 年 12 月 10 日从 MiniLM 后续跑，首项是冻结清单第 2 个模型 `BAAI/bge-m3` 的 FP16。默认搜索选中保留厂商 FP16 GELU 的候选。P800 上连续两个窗口的 64 对交错前向均慢于 eager，队列停在此处。该模型的 FP32 和后续 747 个模型尚未在本次续跑中发出。[批次停点](../../work/2026-12-10/gelu3-749-resume/stop.json)

## 历史与本轮的可比结果

加速比取同轮、同精度的 P800 eager 耗时除以 F06 耗时。旧 FP16 与本轮的修订、输入清单和 FP32 参考张量摘要相同。旧 FP16 测于物理卡 3，本轮正式复测用物理卡 5。表中的两条 FP16 均值都按 3 次预热、10 次测量统计。

| 精度与版本 | 计时方法 | eager | F06 | 加速比 |
| --- | --- | ---: | ---: | ---: |
| FP16，旧 `.gelufp32.21` | 10 次均值 | 111.108 ms | 145.842 ms | 0.76184× |
| FP16，本轮 `.fp32islands5.gelu3` | 10 次均值 | 110.682 ms | 180.469 ms | 0.61330× |
| FP16，本轮首窗 | 同进程 32 对交错中位数 | 111.110 ms | 180.159 ms | 0.61673× |
| FP16，本轮复核 | 同进程 32 对交错中位数 | 111.052 ms | 180.167 ms | 0.61638× |
| FP32，历史 `coverage9` | 同进程 32 对交错中位数 | 142.892 ms | 90.767 ms | 1.574× |

旧 FP16 的两个编码图都选中 `inductor_f06_fp32_attention_packed`，每图缓存 391 个参数的转换，实发 98 次厂商 FP32 LayerNorm 和 48 次 FP32 向量 GELU。FP32 `coverage9` 走 P800 调优路径。两条历史成绩对应不同的执行路径。[旧 FP16 整模回执](../../review-local/f06-all-models-20261119/results/d790e737453c38959ca1-float16-1796158681495225153/status.json) · [本轮 10 次均值与整模候选](../../work/2026-12-10/gelu3-749-resume/002-d790e737453c38959ca1/float16/status.json) · [历史 FP32 与 M58 修复](P800-BGE-M3-通用候选与周期访存覆盖-20261209.md)

## 候选在哪一步遗漏了归一化

```mermaid
flowchart LR
    A["FP16 编码图"] --> B["正式候选保留厂商 GELU"]
    B --> C["归一化被拆成两次行归约"]
    C --> D["正式固定前向约 180 ms"]
    A -. "诊断中补入原有归一化边界" .-> E["厂商 GELU + 厂商 LayerNorm"]
    E --> F["同一排序器选中，固定前向约 114 ms"]
```

| 默认搜索实际提出的 FP16 路径 | 用原输入筛选的结果 |
| --- | --- |
| `inductor_native` | 全部公开输出通过，校准均值 257.099 ms |
| `inductor_p800_fp32_islands` | 编码器片段精度门槛拒绝。复算参考值 0.06352648，分支产出 0.06707764，超过该位置上界 0.06671143 |
| `inductor_p800_vendor_fp16_gelu` | 全部公开输出通过，校准均值 179.993 ms，选中 |

FP16 入口从原生 Inductor 开始，按图中发现的机会追加 FP32 计算片段和厂商 FP16 GELU。获选路径在编译前标记 exact GELU，已有的 `preserve_unmatched_norms` 厂商 LayerNorm 边界留在其他 P800 路径里。旧 `packed` 路径也没有进入本轮整模决选。另一条专用残差模板的行宽集合为 64 至 768、步长 64，旧 `.21` 和本轮包均如此。本模型行宽为 1024，独立的厂商 LayerNorm 边界可以处理这个宽度。[本轮各分支回执](../../work/2026-12-10/gelu3-749-resume/002-d790e737453c38959ca1/float16/receipt.json) · [三个发行包中的实际源码位置](../../work/2026-12-10/gelu3-749-resume/diagnostics/operator-comparison.json) · [FP16 候选生成](../../python/triton/experimental/graph_fusion/_whole_model_selection.py) · [厂商归一化边界](../../python/triton/experimental/graph_fusion/_p800_model_layernorm.py)

## 固定输入的中间产物与实发机器码

两批输入分别有 195 和 34 个 token，每批 32 条。24 层编码器每层做两次偏置、残差加法和 LayerNorm。获选路径把三项编到同一个 Triton 核。TTIR 对每个 1024 列输入行先计算 FP32 均值，再计算中心化方差。机器码先把各核的局部和写入共享存储，再逐项读取并串行相加。两个实发镜像的静态指令都含 151 条标量 `add.f.rn`、130 条 `loads.w`、6 处 `sync_group`。两份留档 `.xpubin` 分别与设备实发代码逐字节匹配。[TTIR 与 LLVM IR](../../work/2026-12-10/gelu3-749-resume/diagnostics/residual-norm-ff2008946977) · [长序列汇编](../../work/2026-12-10/gelu3-749-resume/diagnostics/residual-norm-ff2008946977/triton_per__3.asm) · [短序列汇编](../../work/2026-12-10/gelu3-749-resume/diagnostics/residual-norm-65f5a6548f32/triton_per__3.asm)

| 正式运行中的算子 | 每次完整前向 | 三轮逐算子提交加同步的累计中位数 |
| --- | ---: | ---: |
| F06 编码器偏置、残差与 LayerNorm，195 token，`ff2008946977` | 48 次 | 80.20 ms |
| F06 编码器偏置、残差与 LayerNorm，34 token，`65f5a6548f32` | 48 次 | 15.32 ms |
| eager 单独的厂商 FP16 LayerNorm，含两次嵌入归一化，`2198505ddb2e` | 98 次 | 4.48 ms，加法另计 |
| FP16 exact GELU，双方均为厂商镜像 `903a5e4ce24d` | 各 48 次 | F06 42.07 ms，eager 42.16 ms |
| F06 厂商 FlashAttention / SDNN，`b8b2f02d469b` | 48 次 | 10.12 ms |

逐算子同步改变了 CPU 提交和设备执行重叠的程度。整模差额取无插桩交错测量，单处归因取同图替换实验。GELU 的厂商路径和 SDNN 注意力均已实际发射。[逐算子计时与实发指纹](../../work/2026-12-10/gelu3-749-resume/diagnostics/operator-comparison.json) · [固定输入完整发射表](../../work/2026-12-10/gelu3-749-resume/diagnostics/device-images.json)

## 把已有 LayerNorm 边界加回候选集

在空闲物理卡 4 的独立诊断进程里保留正式候选，额外提出“厂商 FP16 GELU + 厂商 LayerNorm”。同一 F06 wheel、运行器、输入和评分前向，沿用现有整模选择器。新候选在两张编码图各标记 49 处归一化。三条通过公开输出的候选校准均值依次为原生 Inductor 257.141 ms、正式 GELU 路径 180.163 ms、追加归一化边界 113.842 ms。选择器选中了第三条。[三条候选和公开输出](../../work/2026-12-10/gelu3-749-resume/diagnostics/norm-candidate-1796854452280584611/gelu-norm-choice.json)

同进程 32 轮交错中位数为 eager **110.986 ms**、正式路径 **179.918 ms**、新增候选 **113.686 ms**。增加这个候选省下 **66.232 ms**，解释本卡 68.932 ms 差额的 **96.1%**，仍比 eager 多 2.700 ms。新增候选换出 98 个原归约核，实际发射 98 次厂商 FP16 LayerNorm，并为其输入生成 96 次编码器逐点运算和 2 次嵌入逐点运算。两边的 GELU、注意力和矩阵设备镜像及次数相同。新增候选对独立 eager FP32 为 0/65,536 超差，最大绝对差 0.000506938。[三路交错样本及逐镜像差异](../../work/2026-12-10/gelu3-749-resume/diagnostics/norm-candidate-1796854452280584611/gelu-norm-choice.json) · [实际进入选择器的诊断代码](../../work/2026-12-10/gelu3-749-resume/diagnostics/norm_choice.py)

## 在已选中的同一张图里只换 96 处调用

原物理卡 5 上，保持矩阵乘、注意力、GELU、嵌入归一化和缓冲区布局，拦截两个原编码器归一化内核。每种实现都执行 48 次长序列、48 次短序列，对同一批输入交错测 12 轮。另取每个形状第一次实际调用的五个操作数逐个克隆，在同一张卡交错测 16 轮。

| 96 处调用的实现 | 固定输入整模中位数 | 长序列单次 | 短序列单次 | 整模对 eager FP32 |
| --- | ---: | ---: | ---: | ---: |
| 正式 Triton 融合内核 | 179.552 ms | 1,664.394 µs | 314.535 µs | 0/65,536 超差 |
| FP16 加偏置及残差，厂商 FP16 LayerNorm | 92.149 ms | 98.736 µs | 65.194 µs | 0/65,536 超差 |
| 保留 FP32 两次相加，厂商 FP32 LayerNorm，写回 FP16 | 98.959 ms | 204.490 µs | 120.834 µs | 0/65,536 超差 |

即使保留 FP32 中间加法，只替换这组调用仍能少用 **80.593 ms**。三种输出均有限。FP16 加法方案和 FP32 加法方案相对原选路分别有 56,567 和 52,940 项改变，最大绝对误差分别为 0.000495136 和 0.000330582，均在该模型的 FP16 公开输出容差内。这个实验在已生成的图里替换调用。前一节从图捕获处加回厂商边界，会重新生成上游的逐点加法，二者对应不同的设备程序。[同图隔离实验及相同操作数的 CPU FP64 对照](../../work/2026-12-10/gelu3-749-resume/diagnostics/same-kernel-1796854621177711480/gelu-stopped-ln-control.json) · [新候选的生成 wrapper](../../work/2026-12-10/gelu3-749-resume/diagnostics/norm-candidate-1796854452280584611/gelu-wrappers-and-machine.tar.gz)

归因归入既有 M58 的 FP16 默认候选覆盖缺口。现有排序器能选中补入的更快实现。视作同精度版本间差异时，旧 `.21` 同时采用不同的注意力、参数缓存与内部计算精度，两个历史均值之差 34.627 ms 来自整条路径，逐算子消融量化的是当前路径相对 eager 的差距。

## 正式验收与停点

正式包 `.fp32islands5.gelu3` 的 SHA-256 前缀为 `2c2939683c32`。模型修订 `5617a9f61b02`，64 条原始文本清单摘要 `44c14d6a714a`，发布者注意力配置为 `eager`。实际编译前向的 12 个分段包括 2 个厂商 GELU 编码图、8 个原生 Inductor 图和 2 个 CPU 图。[运行配置](../../work/2026-12-10/gelu3-749-resume/002-d790e737453c38959ca1/float16/case.json) · [运行时与本地库指纹](../../work/2026-12-10/gelu3-749-resume/002-d790e737453c38959ca1/float16/actual-environment.json)

固定输入公开输出形状为 `[64,1024]`、dtype 为 FP16。按 `atol = rtol = 0.003` 对独立、保留原始权重的同设备 eager FP32 核对，F06 和 FP16 eager 都是 0/65,536 超差，最大绝对差分别为 0.000367031 和 0.000452787。正式 NanoMSMARCORetrieval 在数据集修订 `5a5aa0c3df65` 完成 320 批、5,093 项，nDCG@10 为 **0.62086**。同批 x-benchmark-results `6162495c772d` 的 20261119 A100 FlagGems-off 得分也是 **0.62086**，记录的相对误差为 0%。320 批均有设备发射，其中 4 批观察到 Triton。正式得分对应包含动态形状回退的实际执行路径。新增归一化候选的验证范围是固定原输入的全部公开输出与耗时。[精度与 A100 同批回执](../../work/2026-12-10/gelu3-749-resume/diagnostics/validation.json) · [任务实际发射](../../work/2026-12-10/gelu3-749-resume/002-d790e737453c38959ca1/float16/scoring-dispatch.json)

## 默认搜索的首次实机复核

候选 wheel `20a893a53dbe`、原运行器修订 `0bb68d718289`，同一 P800 物理 5 号卡、原 64 条输入与 eager 注意力配置。新默认入口实际提出原生 Inductor、FP32 计算片段、厂商 FP16 GELU、厂商 FP16 LayerNorm 加 GELU、跨引擎调度共五项。FP32 片段被数值校验拒绝，其余四项参与整模校准。厂商 LayerNorm 胜出，固定输入首窗 eager/F06 为 110.656/113.851 ms，冷启动 212.286 s，65,536 项超差 0，最大绝对差 0.000506938。正式任务的 320 批、5,093 项得分 0.62086，通过同批 A100 验收。[本轮固定前向、候选与正式任务](../../work/2026-12-10/engine-default-retest/ledger-engine2-bge-separate-guards.json)

复查每个候选实际编译的图发现，厂商 LayerNorm 编译了 195、34 token 两个编码器，跨引擎候选只编译了 195 token。四条使用相同原始 FP16 前向的候选分别构造 Dynamo 后端，耗尽原生代码对象的 8 项重编译额度。在第五条路径进入 34-token 编码器时，日志记录期望 195、实际 34，随后退回未编译的执行。这样得出的跨引擎候选 126.415 ms 混入短图回退。修复复用包内的静态捕获入口，仅让同一原生 FP16 前端的候选共享 Dynamo 形状守卫，每条后端仍独立降低、验证和计时。异构前端隔离且保留原生重编译上限。用两个形状的回归检查了四条后端分别编译、形状共捕获两次、乱序调用和精度片段被拒后的结果。[首轮原始日志](../../work/2026-12-10/engine-default-retest/device/runs/20a893a53dbe/bge/1796860240302370197/bench.log) · [通用运行器修复与包指纹](../../work/2026-12-10/engine-default-retest/build-shared-guards.json) · [形状守卫回归](../../work/2026-12-10/engine-default-retest/guard-capture-regression.log)

### 修后两个固定形状均参与竞选

同卡、相同 wheel、同一原输入与注意力配置，新 runner `af74e635c0ec`。五个整模候选实际进入准备，按独立参考验证后，四个获得有效校准耗时。

| FP16 整模候选 | 校准均值 | 结果 |
| --- | ---: | --- |
| 原生 Inductor | 258.442 ms | 通过 |
| FP32 计算片段 | — | 同输入子图参考 0.06352648，得到 0.06707764，高于此项允许上界 0.06671143 |
| 厂商 GELU | 180.969 ms | 通过 |
| 厂商 GELU 和 LayerNorm | 114.556 ms | 通过 |
| 同图比较跨引擎调度，保留厂商 GELU 和 LayerNorm | 114.438 ms | 通过并选中 |

195 与 34 token 的两张图各识别 24 个分块窗口、6 处独立分叉、12 个行块方案。每张图实际提出的 28 个物理计划在去重后均保留，全部通过输出校验。前者选择 `fused/single`，后者选择 `fused-from-join/single`。最终前向两张图均按单流执行，各保留 49 次厂商 LayerNorm 和 24 次 GELU。相对单用厂商 GELU，再保留厂商 LayerNorm 的同轮校准获益 66.413 ms。两条含厂商 LayerNorm 的整模方案仅差 0.118 ms，不能归为并行重叠收益。[整模候选、逐形状决策及实际执行](../../work/2026-12-10/engine-default-retest/ledger-engine2-bge.json) · [实际执行的 wrapper 归档](../../work/2026-12-10/engine-default-retest/device/runs/20a893a53dbe/bge/1796860728362283246/engine-actual-wrappers.tar.gz)

同进程 32 对交错首窗为 eager 112.310 ms、F06 114.599 ms（0.98003×），第二窗为 112.238/114.555 ms（0.97978×）。从空编译缓存开始选优到选定后首次同步为 190.824 s；原 `gelu3` 运行器报告的选择时间为 128.371 s。固定输入的 FP16 输出形状为 [64,1024]，对独立同设备 eager FP32 为 0/65,536 项超差、0 非有限，最大绝对差 0.000506938。NanoMSMARCORetrieval 320 批、5,093 项全部完成，nDCG@10 为 0.62086，与同批 A100、FlagGems 关闭的得分一致；320 批均有设备发射，13 批观察到具名 Triton 核。动态评分出现的其他形状后来触及 Dynamo 原生重编译上限。固定形状的选路和耗时只对应上述 64 条输入。[正式回执](../../work/2026-12-10/engine-default-retest/device/runs/20a893a53dbe/bge/1796860728362283246/verified.json) · [任务原始结果](../../work/2026-12-10/engine-default-retest/device/runs/20a893a53dbe/bge/1796860728362283246/eval.json)

## 剩余约 2.3 ms 的版本与候选核对

在同卡同输入的正式两窗中，F06 比 FP16 eager 分别多用 2.289 和 2.317 ms。对照此前约 113.7 ms 的厂商 LayerNorm 诊断候选，两次运行的 F06 设备序列从第一发到最后一发共 1,204 次全部匹配，eager 的 1,426 次也逐项匹配。符号、机器码摘要、镜像长度、发射配置和顺序均一致。对照窗口中的独立 FP32 参考和两个 FP16 输出也逐位一致。[逐发设备对照](../../work/2026-12-10/bge-version-gap/binaries/ordered-dispatch.tsv) · [两张图实际调用及操作数](../../work/2026-12-10/bge-version-gap/binaries/wrapper-calls.json)

两张编码图的 24 层各有两次将投影结果加上偏置和残差的操作。eager 先调用厂商广播加，再调用厂商逐元素加。F06 把它们合为一个逐点核，读取三个 FP16 操作数，升至 FP32 做两次加法，最后窄化一次，写回矩阵输出缓冲，然后调用同一个厂商 FP16 LayerNorm。每张图各 48 次逐点调用，均命中 `e3940e55a4e2`。该程序的 DMA 每个物理核搬 16 个 FP16，计算再切为每轮 2 个、循环 8 次。每轮发出 6 次标量升精度、4 次标量加和 2 次标量降精度。每处省了一次加法发射，却未利用 P800 的向量加法。[TTXIR](../../work/2026-12-10/bge-version-gap/binaries/residual-e3940e55.ttxir) · [原实发机器码](../../work/2026-12-10/bge-version-gap/binaries/residual-e3940e55.asm)

从两个实发 wrapper 的元数据重新调用本次容器里的 Torch 点算子候选生成器，两种形状的候选均只有 `XBLOCK=1024` 和 `512`。整图的 28 个跨引擎计划改变分块流水和提交顺序，不会自动改写内部逐点 kernel 的这个菜单。用同一原生编译器 `c7165486e621` 重编原 TTIR，1024 对照的镜像与原卡逐字节一致。保持偏置周期 1024、数据类型和运算顺序，只将每个 program 的元素数改为 4096，得到 `6ed501f8c1e5`，TTXIR 出现向量升精度、加法和降精度，LLVM 出现 32 路半精度和 16 路单精度向量。单独把本地存储预算从 512 B 增到 2048 B 仍生成原来的标量镜像。这两个固定形状均能整除 4096；推广到其他形状时须在生成阶段重新证明完整块或生成尾块掩码。[实包点算子菜单](../../work/2026-12-10/bge-version-gap/compiler/menu.json) · [单因素离线编译记录](../../work/2026-12-10/bge-version-gap/compiler/results.json)

M58 的大块本地存储调度代码在旧 `.21`、`coverage9`、`gelu3` 和当前包中均可查到。当前 FP16 的原生、厂商算子和跨引擎候选从原生 Inductor 点算子启发式生成此核，没有同时比较大块实现。归一化专用模板的 64–768 列宽限制在这四包中也相同；当前实发的 1024 列 LayerNorm 已走厂商实现。旧 `fp32_attention_packed` 在当时固定输入为 145.842 ms，未出现在当前五项整模候选中；源码仍保留该分支，现存回执没有显示它能缩小当前 114.6 ms 与 eager 的差距。[逐包源码锚点与摘要](../../work/2026-12-10/bge-version-gap/compiler/wheel-coverage.json) · [按模型、精度和协议配对的版本结果](../../work/2026-12-10/bge-version-gap/cohort/comparison.md)

### 同卡只替换 96 处残差的实测

物理卡 5、原 64 条输入与 FP16 注意力配置，固定长短图使用已选中的两个物理计划。每组在同一进程用随机顺序交错测 32 轮，取同步整模前向的中位数。每次替换只发生在投影结果、偏置与残差相加的 96 个位置，后续的 98 次厂商 LayerNorm 及 48 次厂商 GELU 沿用原实现。第一组同窗 eager 为 110.725 ms。

| 残差实现 | 整模 / ms | 同轮 eager/F06 | 对当前 F06 逐位不同 | 对独立 eager FP32 超差 |
| --- | ---: | ---: | ---: | ---: |
| 当前默认融合核 | 114.835 | 0.964× | 0 | 0/65,536 |
| 厂商算子，按原次序升至 FP32、做两次加法、最后转 FP16 | 97.837 | 1.132× | 0 | 0/65,536 |
| 厂商两次 FP16 加，沿用输出缓冲 | 91.326 | 1.212× | 55,682 | 0/65,536 |

保留原舍入的对照快 16.998 ms，且比同窗 eager 快 12.888 ms。本轮两个 FP16 加中间多做一次 FP16 舍入，最大绝对误差 0.00056738。长图用同一组实际操作数测设备事件，原核 483.29 µs，厂商按原舍入执行 165.01 µs，厂商 FP16 原位两加 57.31 µs。对应主机提交为 22.95、77.89、22.26 µs。整模逐次同步的独立剖析中，F06 的 96 个残差共 29.01 ms，48 次 GELU 在 F06/eager 为 41.93/42.09 ms，98 次 LayerNorm 为 4.86/4.38 ms。正式任务得分见上一节，各替换只核对固定前向。[整模、同输入微测与输出](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-causal.json) · [逐算子计时](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-op-summary.json)

第二组只改变原 TTIR 的分块，采用相同编译参数、偏置周期和运算顺序。当前原 wrapper 为 113.439 ms，以相同方式重新发射 `XBLOCK=1024` 的对照为 113.446 ms，当窗 eager 为 109.447 ms。所有分块的两种形状都与原核逐项相同，整模 65,536 个输出也逐位相同。

| 实发 XBLOCK | 实发镜像 | 发射次数 | 长图事件 / µs | 短图事件 / µs | 整模 / ms |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1024 | `e3940e55a4e2` | 96 | 496.34 | 99.78 | 113.446 |
| 4096 | `6ed501f8c1e5` | 96 | 467.87 | 96.53 | 112.084 |
| 8192 | `69eed2dbbed8` | 96 | 441.36 | 95.51 | 110.805 |

从 1024 加到 8192 回收 2.64 ms，距当窗 eager 仍有 1.36 ms。这个对照验证了 M58 大块候选的价值，也量出了它和保留原舍入的厂商拆分候选之间的差别。两组实验各有自己的 eager 与当前默认对照。[相同 TTIR 设备回执](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-causal-tiles.json) · [实发镜像逐项核对](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-tile-dispatches.json)

```mermaid
flowchart LR
  A[投影结果 + 偏置 + 残差] --> B[当前 FP16 整图候选]
  B --> C[相同的 1024 元素逐点核]
  A --> D[相同舍入的厂商拆分候选]
  C --> E[厂商 LayerNorm]
  D --> E
```

### 为什么加大分块后仍有逐元素地址检查

`XBLOCK=8192` 的 TTXIR 已经把两次加法向量化。偏置读取保留无掩码 `gm2lm`，`offsetState=LocallyContinuous`、`rowLen=1024`、`rowStride=-1`。M58/U26d 此前在 SPLADE 针对无掩码连续行的证明要求每个物理核的包包含完整行，即 `gm.size() % rowLen == 0`。本例恰好反过来：每核 128 个 FP16，偏置周期 1,024 个元素。包起点为 `pid × 8192 + core × 128`，每个包都在一行以内，但 `128 % 1024 != 0`，旧证明在入口返回，降低转入逐项比较地址的路径。带布尔掩码的行与周期前缀优化各有独立入口。[无掩码行证明](../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L761) · [失败后的精确搬运](../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L3865) · [SPLADE 原修复边界](P800-SPLADE-40token-V地址检查与除余-20261202.md)

对本批 49,920 个长图片段和 8,704 个短图片段逐一核对，全部满足 256 B 连续整包读条件。实发 8192 镜像仍在分支前生成 128 条 `mod.s` 和 127 条 `setneq.d`。执行付出了地址计算和比较成本，随后走整包读。慢分支中的 128 次 2 B 读在这两个输入上均不执行。厂商对应算子与 F06 都用 12 个 cluster、每个 64 个 core。[指令及本批实际地址核对](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-residual-issue-facts.json)

通用覆盖需要从地址表达式证明包起点、周期、无回绕和本地连续性，保留错位跨行、非连续和带孔掩码行为。[实发机器码与 LLVM 归档](../../work/2026-12-10/bge-version-gap/device/fp16/1796862177879715590/engine-residual-lowering.tar.gz)

物理卡 5 上进一步做了单因素对照。复取的六个真实操作数与上轮 SHA-256 一致。重编该 8192 核，机器码与原镜像逐字节一致；随后仅在已证明全部连续的原输入上，将偏置读取的 LLVM 条件跳转改为走 256 B 整包读。编译器随之消去未使用的地址运算，设备镜像由 12,144 B 缩到 1,192 B，`mod.s` 从 128 条降至 1 条，地址比较从 127 条降至 0 条。三个方案均各实发 96 次对应镜像，其他算子沿用原图。该诊断只对这两个已经穷举证明的形状启用。

| 同一进程交错 32 轮 | 固定输入整模 / ms | 相对当窗 eager |
| --- | ---: | ---: |
| P800 FP16 eager | 111.281 | 1.000× |
| 当前原核，1024 | 114.216 | 0.974× |
| 8192，保留逐项验证 | 111.463 | 0.998× |
| 8192，已证明整包连续 | **95.142** | **1.170×** |

去掉地址检查及随之失去用途的慢分支，整模独立省 16.322 ms，32/32 轮均改善。长图单次设备事件 424.13→140.65 µs，短图 92.06→37.20 µs，CPU 提交分别 13.64→13.73 µs、12.28→12.30 µs。各 F06 输出摘要与原回执一致，独立同设备 FP32 超差 0/65,536。95.142 ms 对应固定输入的进程内诊断，正式 wheel 与任务得分仍取正式回执。[单因素整模、同操作数及全部输出](../../work/2026-12-10/bge-version-gap/device/branch-control/fp16/1796862800353464630/engine-proven-bias.json) · [原 8192 汇编](../../work/2026-12-10/bge-version-gap/device/branch-control/fp16/1796862800353464630/engine-bias-guard.s) · [消除重复检查后的汇编](../../work/2026-12-10/bge-version-gap/device/branch-control/fp16/1796862800353464630/engine-bias-proven.s)

### 有偏置矩阵乘遗漏了直接加向量偏置的 FP16 候选

两张编码图的 Q、K、V 和前馈上投影合计 192 次。当前 `extern_kernels.addmm(..., out=buf)` 对每次调用发射整张偏置广播、矩阵乘和全尺寸加法。eager 在矩阵乘后直接加一维向量偏置。当前线性层偏置写回优化的类型条件限制在 FP32。物理卡 4 的独立对照只改这 192 个调用，继续把矩阵乘写入原输出缓冲，然后在该缓冲上直接加偏置。四种真实形状的矩阵乘与加法结果共 37,519,360 项逐位一致，整模从 1,204 发降至 1,012 发，192 次额外广播全部消失，112 个二维拷贝保留。按四种相同操作数的实发序列替换原图，能逐发重建新整模序列。[现有 FP32 入口条件](../../python/triton/experimental/graph_fusion/_p800_linear_epilogue.py#L85) · [同输入、同图、逐发替换回执](../../work/2026-12-10/bge-version-gap/binaries/projection/fp16/1796862538386023636/projection-verification.json)

| 同一张卡同一窗口，32 轮 | 整模 / ms | 对默认 F06 的改善 / ms |
| --- | ---: | ---: |
| eager | 111.739 | — |
| 当前 F06 | 114.956 | — |
| 仅 192 处直接加偏置 | 112.596 | 2.360 |
| 仅 96 处残差改用 4096 分块 | 113.499 | 1.457 |
| 直接加偏置和 4096 残差同时启用 | 111.139 | 3.817 |
| 仅残差改用历史 M58 调度的 32768 分块 | 116.563 | −1.607 |

直接加偏置在 32 个配对轮次中全部快于默认，四种形状都保留了各自原矩阵乘的设备镜像。组合在这一个窗口 32/32 轮快于 eager，两个中位数相差 0.600 ms，所有 F06 变体的 65,536 项输出均与原默认逐位相同。旧的大块参数在这个算子上会变慢，应让不同合法方案按形状实测竞争。[交错整模原始样本](../../work/2026-12-10/bge-version-gap/binaries/projection/fp16/1796862538386023636/engine-projection.json)

### FP32 与历次回执的关系

在同一物理卡 4 上，`coverage9` 与 `engine2` 的 FP32 固定输入发射逐项一致，包括 838 次 F06、1,424 次 eager。F06 耗时缩短 0.459 ms，eager 缩短 1.216 ms，使加速比从 1.57427× 变到 1.56881×。最新实发保留 48 次向量 exact GELU、98 次厂商 LayerNorm、48 次 SDNN FlashAttention，全部公开输出与 `coverage9` 逐位相同。此前接近 1.59× 的回执也是 FP32。[FP32 版本逐发对照](../../work/2026-12-10/bge-version-gap/binaries/fp32-coverage9.json) · [同配置跨模型对照](../../work/2026-12-10/bge-version-gap/cohort/comparison.md)

## M58 / U26d 和 M60 的通用修复覆盖

两条原始修复都在。残差点算子进入的无掩码搬运可追溯到 M58/U26d 的 SPLADE 行证明；投影的直接向量偏置有独立编号 M60，旧实现明确限定单位系数的 FP32 `addmm`。旧 M60 表中的 FP16 结果对应整模型输出精度，其内部矩阵乘使用了 FP32。此前只恢复厂商 FP16 LayerNorm，仍留下了两个独立缺口。[原行证明与原实机验证](P800-SPLADE-40token-V地址检查与除余-20261202.md) · [最初的行偏置 issue](../FlagTree问题修复索引.md#m60)

| 原有修复 | 本轮通用覆盖 | 边界处理 |
| --- | --- | --- |
| M58 / U26d 无掩码包包含完整行，已能合并读 | 以实际每核包长与逻辑行宽的较小值为证明单位，验证它整除两者，再核验真实 lane 顺序和单位步幅。行中包含多个对齐包也能直接搬运 | 对起点非负、对齐及有符号回绕保留保护。未知、错位、跨行或非连续访问走原语义。带孔掩码沿用各 lane 的谓词 |
| M58 大块分块已在另一条调度路径 | 在默认跨引擎路径中，较小 FP16 操作数参与大幅面一维 FP16 逐点运算时，将 4096、8192 加入原生点算子候选。先按最大候选生成下标与掩码，再在每个实际形状上计时 | 原生完整图继续竞选。固定分块、归约、二维或三维分块以及缺少静态迭代范围的内核保留原选择 |
| M60 FP32 行偏置可直接写回私有输出缓冲 | 在 Inductor 原有融合完成后，给剩下的 FP16 `addmm` 提出“矩阵乘写回结果缓冲、直接加行向量”的备选。包括一维向量、单行视图和行步幅为零的扩展视图 | 单位 α、β 且设备、dtype、内积维度和偏置形状匹配。显式调用方 `out=`、非单位缩放及不同的逐行偏置保留原实现。候选参与计时前，在相同输入上核对整张子图的每个返回值和别名关系 |

对同一份残差 TTIR 使用新库 `1a16b4669adf` 编译，8192 分块的汇编由 128 次取余、127 次地址比较变为 1 次取余、0 次比较。LLVM 正常路径直接发 256 B 的偏置读，仍保留有条件的 2 B 异常循环。这个机器码来自通用源代码，区别于上一节仅对两个已知输入固定分支的实验。原 1024 分块实发镜像可以逐字节重建。[四种分块的编译指纹与机器码](../../work/2026-12-10/bge-packet-bias/ir/results.json) · [无掩码搬运源码](../../third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L761)

投影候选保留的是先由矩阵乘落盘 FP16，再加偏置的路径。对别的形状，原 `addmm` 有可能先在 FP32 累加器中加偏置，再落盘 FP16。舍入敏感负例只在第二个返回张量的最后一项产生差异，比较器逐项发现差异、拒绝该候选，继续执行原生方案。三种两层投影的 CPU 降低覆盖行向量、带偏移非连续视图与广播视图，各 132 个输出逐位一致。[候选生成与写回](../../python/triton/experimental/graph_fusion/_p800_linear_epilogue.py#L43) · [定向回归](../../work/2026-12-10/bge-packet-bias/bias/target-regression.log) · [连续两次投影的布局核对](../../work/2026-12-10/bge-packet-bias/bias/cpu-writeback.log)

### 候选与边界回归

同一对新 wheel 与原生库在 P800 上完成 33 组 DMA 回归，涵盖旧 SPLADE 整行布局、带孔掩码、不齐周期和 int32 边界。残差/LayerNorm 发布集另有 144/144 通过。对总长 196,608、200,704 和 196,645 的 FP16 前向，逐个执行原生与扩展的四种分块：12/12 全部逐位符合 FP32 两加后一次窄化的参考，输出两端各 8,192 个保护元素保持原值。第二种形状可整除 4096、不可整除 8192，三读一写都正确保留尾部掩码；第一种完全整除可以消去掩码，第三种奇数尾在 384 周期上通过。三种形状分别选择 4096、4096、8192。[尾块实发和保护区](../../work/2026-12-10/bge-packet-bias/packet-tail/verification.json) · [周期与带孔掩码](../../work/2026-12-10/bge-packet-bias/boundary-card4-repeat/periodic_dma.log) · [旧无掩码转置回归](../../work/2026-12-10/bge-packet-bias/prior-transpose6/test_unmasked_transpose_preserves_row_hint.log) · [发布回归](../../work/2026-12-10/bge-packet-bias/release-card6/public.json)

### 本地编译器与默认 wheel 的原配置整模复测

本地 FlagTree 的 XPU→LLVM 降低负责残差内核里的偏置包读。用该 C++ 源码重编的 `libtriton.so` 为 `1a16b4669adf`。P800 固定输入前向的 96 次残差均选中 8192 分块，实发指令与同一 TTIR 通过新库编出的 `28a478d9f944` 逐字节相同。投影走的是生成包装器内的 `extern_kernels.addmm(..., out=buf)`。额外广播和稠密加法的实际镜像均来自厂商 `libxdnn_pytorch.so`。因此在本地 FlagTree 的 Inductor 适配层增加 M60 向量偏置选择，保留原矩阵乘和原生候选。两张编码图分别选中 `vector-bias/dual-cluster-first` 和 `vector-bias/single`，各覆盖 96 个投影。一次固定前向的广播从 194 发降为 2 发，稠密加法从 192 发降为 0，直接加向量偏置从 0 发增为 192 发，设备总发射从 1,204 降至 1,012。[实际源码、厂商镜像与包装器](../../work/2026-12-10/bge-packet-bias/source-and-dispatch.json) · [残差实发机器码](../../work/2026-12-10/bge-packet-bias/device/runs/ee22de3c12f5/bge/1796863465533900901/issued-residual.json)

| 同一物理卡 5、原 64 条输入、FP16 固定前向 | eager / ms | F06 / ms | eager ÷ F06 | 空缓存冷启动 / s |
| --- | ---: | ---: | ---: | ---: |
| 上一版 engine2，32 对交错 | 112.310 | 114.599 | 0.9800× | 190.824 |
| 本轮默认候选，第一窗 32 对交错 | 111.284 | 93.031 | 1.1962× | 203.796 |
| 同一进程第二窗 32 对交错 | 111.309 | 93.059 | 1.1961× | — |

原模型修订 `5617a9f61b02`、输入指纹 `44c14d6a714a`。新 wheel `ee22de3c12f5` 的 FP16 公开输出与上一版逐位一致。相对独立 P800 eager FP32，65,536 项中超差 0，非有限值 0，最大绝对差 0.00050694。完整 NanoMSMARCORetrieval 任务 320 批、5,093 项，nDCG@10 为 0.62086，与 20261119 批次 A100 的 FlagGems 关闭得分一致。其 320 批均有设备发射，13 批观察到具名 Triton 内核。表中加速比只计原 64 条输入的一次完整前向，空缓存冷启动比上一版增加 12.972 秒。[原 wheel 回执](../../work/2026-12-10/engine-default-retest/device/runs/20a893a53dbe/bge/1796860728362283246/verified.json) · [新 wheel、逐项结果和任务回执](../../work/2026-12-10/bge-packet-bias/device/runs/ee22de3c12f5/bge/1796863465533900901/verified.json)

更宽的本地 CPU 选择器测试在新旧两版有相同的 10 项失败（含子测试）。本轮新加的分块测试通过。设备端 DMA 边界回归 33/33，发布检查 144/144。[CPU 新版](../../work/2026-12-10/bge-packet-bias/model-inductor-cpu.log) · [CPU 对照版](../../work/2026-12-10/bge-packet-bias/model-inductor-parent.log) · [设备边界回执](../../work/2026-12-10/bge-packet-bias/native-validation.json)

## 修后仍可消除的搬运、可重叠的计算和须保留的舍入

在原物理卡 5、原始 64 条文本和原注意力配置上，固定两个已选编码图，重现正式 wheel 一次前向的 1,012 次发射。顺序和 22 种设备程序的 SHA-256 全部吻合，9 个 Inductor 内核可与其编译产物逐字节对齐。下表是同进程进程内替换的热态整模中位数。各窗口内每条路径先预热 3 次，再与 eager 和其他路径随机交错 16 轮，窗口全程独占。全部候选的 FP16 嵌入都与 wheel 逐位相同，对独立 P800 eager FP32 为 0/65,536 超差，最大绝对差 0.00050694。[正式包回执](../../work/2026-12-10/bge-packet-bias/device/runs/ee22de3c12f5/bge/1796863465533900901/verified.json) · [联合对照与逐发射核验](../../work/2026-12-10/bge-post-packet-analysis/joint-verification.json)

| 热态固定前向 | 第一窗 / ms | 第二窗 / ms |
| --- | ---: | ---: |
| P800 eager FP16 | 109.845 | 109.735 |
| 当前正式 wheel | 91.712 | 91.684 |
| 只跨层复用一次准备好的二值掩码 | 87.750 | 87.731 |
| 只在残差核内复用偏置包并合并读等待 | 87.665 | 87.658 |
| 上述两项一起启用，保留原长图六处并行 | 83.673 | 83.676 |
| 上述两项一起启用，两图都串行提交 Q/K/V | 83.597 | 83.620 |
| 长图重叠 Q/K 偏置和 V 投影，短图仍串行 | **83.168** | **83.177** |
| 仅短图重叠 Q/K 偏置和 V 投影，长图串行 | 83.698 | 83.704 |

两窗中组合最快的实测方案相对同轮 eager 为 1.3207× 和 1.3193×，相对当前 wheel 分别缩短 8.543 和 8.507 ms。该实验未打新 wheel，也未重算 NanoMSMARCORetrieval 得分或冷启动。正式任务记录沿用上一节的 0.62086。[各轮原始样本](../../work/2026-12-10/bge-post-packet-analysis/joint-runs/1796865903981167030/engine-joint.json)

### 掩码产生在图上，偏置重复读取发生在 FlagTree 后端

每张图有 24 个读取同一输入的 `constant_pad_nd → slice → expand → attention`。包装器把它们排成六组，每次写四个逻辑张量。四条 `tl.store` 的值与下标相同，目标指针各异。跨组逐位核对与设备实发确认，两张图合计可省 46 份有效 FP16 写出，约 55.0 MiB。正式 FP16 跨引擎入口单独编译物理候选，向量偏置分支安装了投影的 post-pass。已有 UForm3 跨层复用 pass 安装在另一条调优入口。该缺口复现了 CamemBERT 的同类跨层物化。D08 的原修复优化的是单次展开。[实际 ATen 图](../../work/2026-12-10/bge-post-packet-analysis/joint-runs/1796865903981167030/engine-replay-graphs.json) · [四条写回](../../work/2026-12-10/bge-post-packet-analysis/wrapper-195.py#L291) · [跨引擎入口](../../python/triton/experimental/graph_fusion/_engine_runtime.py#L361) · [已有共享 pass 的安装点](../../python/triton/experimental/graph_fusion/_model_inductor.py#L1739) · [UForm3 记录](P800-UForm3修后剩余延迟归因-20261201.md#L61)

在原输入上只复用 FP16 掩码，整模已省 2.96–3.02 ms。对原掩码只做一次 FP32 打包，两窗为 88.013 和 87.970 ms。输入是 0/1，直接准备数值为正零与 −65,504 的 FP32 掩码，两形状与原掩码逐位相同。48 次旧的二维复制、48 次 FP16→FP32 转换、12 次原掩码核全部消失。新准备步骤共 14 发，整模总发射 1,012→918。仍保留 64 次其他二维复制、48 次厂商 `nan_to_num` 与 48 次同镜像 SDNN 注意力。任意浮点加性掩码需保留特殊值和有符号零的契约；同一次前向共享需验证源、形状、有效步幅和别名写入。[逐项掩码与逐内核计数](../../work/2026-12-10/bge-post-packet-analysis/verification.json) · [实发顺序](../../work/2026-12-10/bge-post-packet-analysis/issued-order.tsv)

96 次残差核均已命中 M58/U26d 的 256 B 快路。LLVM 在网格循环外算出了只与核编号有关的偏置地址 `%19`，实际 `gm2lm_v3(... %19, 256)` 仍在循环内。机器码反复从同一对寄存器 `r[15:16]` 读取偏置。正常路径三个独立本地缓冲分别等待输入到齐。现有 `groupLoads` 在同一基本块内分组，偏置快慢分支切开了这三读；`pipelineLoop` 收到四条静态读指令，其中一条来自 2 B 回退路径，也超过了三读上限。实测 96 处偏置均与写回缓冲不别名。按原网格和有效核数计算，每个核每次调用只取一份偏置可把全前向该项的 GM→LM 请求量从 687 MiB 降到 18 MiB；这两个数按指令计算，设备外存总线流量未采样。[LLVM 循环与读取](../../work/2026-12-10/bge-post-packet-analysis/machine/28a478d9f944/current.dma.llir#L19) · [实发反汇编](../../work/2026-12-10/bge-post-packet-analysis/machine/28a478d9f944/issued.asm#L93) · [FlagTree DMA 分组与流水代码](../../third_party/xpu/tools/xpu-dma-opt/xpu-dma-opt.cpp#L277)

取同一份 LLVM 单独改循环外偏置读和合并等待读，按原工具链重编。原始镜像 `28a478d9f944` 可逐字节复现。每个变体只替换 96 次残差，其余 916 次发射的顺序和镜像逐项一致。单改偏置搬运两窗省 2.74–2.80 ms，单合并等待省 0.84–0.88 ms，两者合用省 4.05–4.06 ms。长图单次残差设备时间 141.93→70.81 µs，短图 39.61→26.66 µs。两形状原操作数的 6,389,760 与 1,114,112 项输出均逐位相同。实测输入均走对齐快路；诊断镜像保留 2 B 回退分支，通用发布仍需要尾块、错位、空洞及别名覆盖。[四个机器码、实测操作数和整模](../../work/2026-12-10/bge-post-packet-analysis/runs/1796865535903464563/engine-cache.json) · [组合变体 LLVM](../../work/2026-12-10/bge-post-packet-analysis/runs/1796865535903464563/engine-cache-cached_joined.llir)

用原运行器的 PyTorch 2.9.0 重建两份已归档 ATen 图，把当前源码的 `SharedAttentionPadding` 直接作用在原拓扑上。长图右补 5 列，短图右补 6 列，两图各自从 24 个 pad 变为 1 个，24 个消费者都连到各自的共享结果。此项只检查已有 pass 的图覆盖；上面的设备收益来自原输入整模替换。已有 pass 可复用 FP16 结果，进一层共享厂商输入所需的连续 FP32 掩码才能收回旧的逐层类型转换。[原图 pass 重放](../../work/2026-12-10/bge-post-packet-analysis/padding-pass-replay.json) · [现有 pass](../../python/triton/experimental/graph_fusion/_p800_encoder_io.py#L70)

### 两个引擎在完整前向的重叠

```mermaid
flowchart LR
    QK["Q、K 矩阵乘完成"] --> B["Cluster 给 Q、K 加偏置"]
    QK --> V["SDNN 计算 V 矩阵乘"]
    V --> VB["给 V 加偏置"]
    B --> A["注意力读取 Q、K、V"]
    VB --> A
    M["每张图准备一次只读掩码"] --> A
```

默认候选已在长图的六处重叠原掩码与 Q 投影。61 个完整设备区间全部重叠，中位 303.42 µs。复用掩码以后，再利用另一对独立操作。当前包装器把 `mm(out) → add(out,bias,out)` 作为一次矩阵调用交给调度器。Q、K 和 V 来自同一只读激活、写入不同缓冲，因此 Q/K 矩阵结果就绪后，Cluster 可做两次偏置加，SDNN 同时做 V 投影，注意力在两支完成后读取。[原包装器](../../work/2026-12-10/bge-post-packet-analysis/wrapper-195.py#L809) · [行偏置调用内部](../../python/triton/experimental/graph_fusion/_p800_gemm_candidates.py#L146) · [调度器的矩阵边界](../../python/triton/experimental/graph_fusion/_engine_cover.py#L18)

在完整前向 XProfiler 时间线上，先提交偏置时，长图 277/277 处实际重叠，中位 65.59 µs，短图 268/280 处超过 0.5 µs，中位 28.04 µs。先提交矩阵的两组也重现了该重叠。每轮与两图串行的联合方案配对，长图节省 0.431 和 0.423 ms；只开短图反而分别多用 0.053 和 0.091 ms。短图存在物理重叠，提交与同步等整条路径的成本抵消了收益。单独循环调用 Q/K/V 的实验受 CPU 提交间隔影响，V 晚于首个偏置约 94 µs，未复现整模时间线里的重叠。另试 48 个 MLP 上投影与 GELU 沿行切为两块，两流方案使设备发射从 1,012 增至 1,156，两窗仍比同轮正式候选慢约 0.60–0.62 ms。[整模与独立调用的硬件时间线](../../work/2026-12-10/bge-post-packet-analysis/hardware-overlap.json) · [两流与串行的逐轮对照](../../work/2026-12-10/bge-post-packet-analysis/verification.json)

### 舍入和仍然物化的边

残差内核三个 FP16 操作数扩到 FP32，依次做两次向量加法，写回时只窄化一次。固定输入的二值掩码可以免去中间 FP16 往返。投影偏置加到 GELU 之间的舍入则能改变结果。取两张图第一层上投影的实际矩阵乘结果及偏置，各抽取 131,072 个值，使用同一个 P800 FP32 GELU，唯一变量为偏置加之后是否先按 FP16 舍入。最终 FP16 结果分别有 71,667 和 57,369 项改变，最大绝对差 0.00390625 和 0.001953125。融合可以在寄存器中保留 M67 的舍入语义，独立中间缓冲和算术舍入可分别处理。[舍入操作数与逐项结果](../../work/2026-12-10/bge-post-packet-analysis/verification.json) · [残差加与窄化](../../work/2026-12-10/bge-post-packet-analysis/machine/28a478d9f944/current.llir#L89)

按当前形状计算，48 次上投影加偏置后传给 GELU 的有效写回加重读为 2.68 GiB，96 次残差交给 LayerNorm 的对应量为 1.34 GiB。这两项是算子边界上的张量字节量，尚未测得采用保留舍入的融合实现能收回多少耗时。[按形状与位宽计算的明细](../../work/2026-12-10/bge-post-packet-analysis/machine-evidence.json)

## D08、M58、M60 的通用修复与 M67 舍入回归

本地 FlagTree 编译器和 F06 的默认候选入口已补齐三处覆盖。候选按实际输入形状竞速，保留原生 Inductor 方案及输出契约校验。固定前向使用修订 `5617a9f61b02`、输入指纹 `44c14d6a714a`、原注意力配置以及 81.70.153.29 的物理卡 5（PCI `0000:9c:00.0`）。F06 wheel 为 `88d9352cf390`，`libtriton.so` 为 `1a16b4669adf`，后端 DMA 工具为 `5dc7a43ef992`。[构建清单](../../work/2026-12-10/bge-general-reuse4/build.json) · [原生组件](../../work/2026-12-10/bge-general-reuse4/runtime.json) · [整模回执](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/verified.json)

本轮验收使用本地构建的候选 wheel 及配套 DMA 工具。验收时仓库的发布指针指向 `8536e890bd3b`。[发布清单](../../packaging/f06/active-release.json)

| Issue | 机器码或中间产物定位 | 通用修复及实测 |
| --- | --- | --- |
| D08 | 同一掩码的 24 个私有 padding 在两张编码图上反复物化。首版只合并生产端，Inductor 的 CUDA SDPA 布局约束又把 195 和 34 列补成 200 和 40 列。 | 在无写入、无别名逃逸、完整裁回逻辑宽度的区域共享已舍入的加性掩码。仅对此已证明布局的 P800 FP32 偏置保留紧密行距。Q/K/V 继续使用原布局规则。每图少 23 处重复 padding。固定前向的二维复制 112→64 发，厂商 FP16→FP32 转换 48→2 发。[包装器两版对照](../../work/2026-12-10/bge-general-reuse4/constraint-evidence.json) |
| M58 / U26d | LLVM 已将偏置地址移至网格循环外，完整的 256 B 搬运仍在循环内，三次读等待分布在多个基本块。 | 首次需要时取整包，完整包在本地复用。部分掩码分支逐次读取并清除有效位。运行时检查与所有核的输出写区间是否重叠。三个独立本地缓冲共用尾部等待，快路径从三道等待降为一道。实发残差 96 次，镜像与该 LLVM 编译产物逐字节一致，静态 `mfence` 从 6 条降至 4 条。[后端 pass](../../third_party/xpu/tools/xpu-dma-opt/InvariantPacket.h) · [323d8251abb2](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/machine/323d8251abb2/residual.asm) · [LLVM 和实发核验](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/issued-residual.json) |
| M60 | 同输入投影的矩阵与偏置原先都封装在一个外部调用内，掩码生产端的调度也影响整体选优。 | 在已分配缓冲区上核对形状、视图、`out=`、复用和写区间。前面投影的偏置与后续矩阵乘可以并发。用单向就绪事件放行偏置流，已向两个引擎提交独立工作后等待偏置流完成，随后才能提交下一道 Cluster 偏置加。长图实选 `shared-projections/single`，短图实选 `shared-projections/single`，每图有 24 组可评估的兄弟投影。[候选、竞速和实际执行](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/verified.json) |
| M67 | 先前用实际上投影操作数验证，略去偏置加到 GELU 之间的 FP16 舍入会改变输出。 | 保留投影和偏置写回 FP16 的先后顺序，残差保持两次 FP32 加和一次窄化。这次前向的 48 发 GELU 与上一正式包使用同一设备程序。[舍入见证和保护区](../../work/2026-12-10/bge-general-reuse2/packet-tail/issued/result.json) |

```mermaid
flowchart LR
    P["同源加性掩码只准备一次"] --> A["逐层 attention"]
    Q["同源投影、输出互不覆盖"] --> S["串行，长短图均选中"]
    Q --> X["另行竞速：Cluster 加偏置与 SDNN 投影重叠"]
    S --> A
    D["残差偏置首次有效读取"] --> L["完整包在本地复用"]
    L --> N["残差加法及原 FP16 写回"]
```

每张编码图有 24 组符合条件的同源投影。下表比较将全部 24 组设为同一种发射顺序时的整张编码图中位耗时，包含等待和提交。两张图还试跑了按组混合的发射顺序。下表内的耗时与整模型计时分别采样。[各候选逐轮原始计时](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/all-path-audits.json)

| 编码图 | 串行 / ms | 矩阵先提交 / ms | 偏置先提交 / ms |
| --- | ---: | ---: | ---: |
| 195 token | **60.399** | 61.277 | 61.264 |
| 34 token | **13.971** | 16.672 | 16.718 |

| 同卡同输入的完整 FP16 前向 | eager 中位数 / ms | F06 中位数 / ms | eager ÷ F06 | 空缓存首次选优 / s |
| --- | ---: | ---: | ---: | ---: |
| 上一正式候选，第一窗 | 111.284 | 93.031 | 1.1962× | 203.796 |
| 修复候选，第一窗 32 对 | 111.610 | 84.906 | 1.3145× | 232.902 |
| 修复候选，同进程第二窗 32 对 | 111.566 | 84.888 | 1.3143× | — |

每次固定前向的设备发射总数由 1,012 变为 912。两窗 F06 热态分别节省 8.125 和 8.171 ms，空缓存首次选优多用 29.106 s。相对独立 P800 eager FP32，按 `abs(actual - ref) > 0.003 + 0.003 * abs(ref)` 判超差，`[64, 1024]` 公开输出 0/65,536 超差，非有限值 0，最大绝对差 0.000506938。与上一正式候选的固定输出逐位一致。完整 NanoMSMARCORetrieval 任务 320 批、5,093 项，数据集修订 `5a5aa0c3df65`，nDCG@10 为 0.62086，20261119 批次 A100、FlagGems 关闭为 0.62086，相对误差 0.00%。结果仓库提交 `6162495c772d`。320 批有设备发射，13 批在任务跟踪中出现具名 Triton 核。[上一正式候选](../../work/2026-12-10/bge-packet-bias/device/runs/ee22de3c12f5/bge/1796863465533900901/verified.json) · [任务和同进程配对计时](../../work/2026-12-10/bge-general-reuse4/device/runs/88d9352cf390/bge/1796869767017388304/verified.json)

P800 另做了 15 种偏置和输出存储关系及分块组合。原程序和修后程序分别运行，完整包、部分包切换、首块别名、内部别名和保护区均逐项通过。9 组不同宽度、带孔或含非有限值的加性偏置及注意力结果通过。用覆盖固定和动态输入的四种形状，对同一组操作数循环提交串行和两种跨流顺序，共 2,136 组，267 个完整 Q/K/V 张量、191,397,888 项与串行逐位一致。相同原生编译工具的 29 个访存回归、三种长度各四个原生分块选择及本 wheel 的 144 项发布检查通过。[别名和掩码](../../work/2026-12-10/bge-general-reuse4/alias-card4/result.json) · [双流回归](../../work/2026-12-10/bge-general-reuse4/alias-card4/sibling-stress.json) · [原生分块选择](../../work/2026-12-10/bge-general-reuse2/packet-tail/issued/result.json) · [发布检查](../../work/2026-12-10/bge-general-reuse4/release-card4/public.json)

三个过渡包均通过固定输入，在完整评分第 2、1、3 批分别停止产生新发射。第二版两次抓栈均停在整图执行后的流同步。第三版把 V 的偏置推迟到会合后，在 `[16,14]` 输入校准混合投影顺序时仍停止发射。最终版保留单向就绪事件，在偏置流结束后再回收事件，完成全部 320 批。[第一版运行](../../work/2026-12-10/bge-general-reuse/superseded-receipt.json) · [第二版同步栈](../../work/2026-12-10/bge-general-reuse2/score-sync-stacks.txt) · [第三版运行栈](../../work/2026-12-10/bge-general-reuse3/scoring-samples.jsonl)

上投影到 GELU 的 2.68 GiB 和残差到 LayerNorm 的 1.34 GiB 仍是按张量形状统计的中间写回与重读。保留舍入后把这两个边界并入单核的整模收益仍待实测。[字节数和舍入证据](../../work/2026-12-10/bge-post-packet-analysis/machine-evidence.json)
