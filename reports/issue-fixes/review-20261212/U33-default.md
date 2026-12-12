[最新 U38 至 U42 复测](U38-U42.html)  ·  [返回审核表](审核.html#U19)  ·  [此前的机器码定位](U19.html)  ·  [发射与缓存历史诊断](U19-JIT.html)  ·  [Markdown](U33-default.md)

# XPU JIT 的通用发射优化与覆盖边界

2026-12-12　·　P800 KL3　·　U33 至 U40　·　本地审核

**已在工作区默认启用，未达到全场景覆盖。** 2026-12-12 U33 与 U37 默认版本联测。P800、FP32 sigmoid，官方加 U19 和工作区每次同步调用的配对中位数分别节省 1.700 和 1.649 µs，仍比 eager 慢 2.980 和 2.479 µs。原生官方加运行时和负零常量补丁 111/111，含 U19 和工作区各 154/154。两机关闭加速各 111/111。扩展各 33 组的同步耗时配对中位数都下降，数值一致，逐位各 30 组一致。取负符号、普通描述符直接读写与 SDNN BF16 常量填充另列。

[![五种发射入口的配对改善及剩余差距](U33-default.svg)](U33-default.svg)

[官方 c85deb785 完整补丁](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/U33-U37-default.patch) · [本次工作区增量](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/U33-U37-workspace.patch) · [运行时与测试](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/U33-default.patch) · [负零常量单独增量](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/U37-default.patch) · [核验结果](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/verified.json)

官方目录保持干净。完整补丁含 D03 的既有网格修正和本轮回归测试。U19 的设备优化沿用已有补丁，单独见 [U19 默认优化](U19-default.html)。工作区版本以 feaf3f969 和既有改动为基础，loc5 的旧 SDNN 接口适配仅限测试包。没有更改已安装的系统运行时、外发代码或更新整模成绩。

## 1　为什么命中缓存仍有开销

此前 #1330 只在固定网格且没有关键字等条件下使用快捷代理。传入 num_stages 就会回到完整 run。#1488 另有显式扁平发射接口，无法自动覆盖这些调用。旧代理还另存了核对象，清缓存和后加钩子可能失效。

现在只保留固定元组网格的调用入口。各入口沿用同一套特化、参数绑定与当前设备缓存。只在两个标准发射钩子链均为空时省去元数据，按签名顺序选取当前指针和标量。描述符、嵌套值、隐式通信上下文和打印诊断走原有参数展开。每次读取流，保留全局值检查、预钩子以及编译回调。没有缓存用户张量和地址。

设置 `TRITON_DISABLE_LAUNCH_FAST_PATH=1` 后再启动进程可关闭发射加速。键值、回调和常量正确性修复仍保留。实际测试覆盖进程开关、预热后动态关闭及重新启用。

| 已预热的原例 12 次 | 旧入口 | 默认入口 |
| --- | --- | --- |
| 参数绑定 / 参数特化 | 12 / 24 | 12 / 24 |
| 发射元数据 / 空钩子调用 | 12 / 24 | 0 / 0 |
| C 发射 / 重编译 | 12 / 0 | 12 / 0 |
| 通用核表 / 键表条目数 | 3 / 3 | 3 / 3 |

跟踪器对同一宿主 C 函数保留两个名称。C 与 old_C 是同一事件的两个标记，不能相加。C 指针检查的另一实验版本收益小且扩大协议改动，未采用。

## 2　同核、同卡、同输入的配对结果

原例为 FP32，512 个程序，每块 8192 个元素。调用显式传 num_warps=8、num_stages=1 和 is_sdnn=False。每组预热后交替先后顺序，3 轮各 131 对。主机列仅计提交耗时，同步列计开始调用至设备同步完成。每个变化值均取同一对时间差的中位数，和两个单独中位数的差可能不同。

| 设备实现 | 旧同步 µs | 新同步 µs | 同步节省 | 主机节省 | 同步节省中间 50% | 回执 |
| --- | --- | --- | --- | --- | --- | --- |
| 官方原版设备码 | 90.269 | 88.548 | 1.720 | 2.270 | 1.349 至 2.170 | [u33b5p](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5p/data.json) |
| 官方 + U19 | 64.259 | 62.558 | 1.700 | 2.250 | 1.350 至 2.070 | [u33b5s](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5s/data.json) |
| 工作区 + U19 | 65.864 | 64.224 | 1.649 | 2.180 | 1.291 至 2.159 | [u33b5m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5m/data.json) |

| 独立 eager 对照 | 新同步 µs | eager µs | 比 eager 多用 | 比 eager_out 多用 | 设备码 SHA-256 前缀 |
| --- | --- | --- | --- | --- | --- |
| 官方原版设备码 | 89.248 | 60.549 | +28.889 | +30.619 | 23b12b047f17 |
| 官方 + U19 | 63.278 | 60.229 | +2.980 | +4.741 | 0229bcf97a48 |
| 工作区 + U19 | 64.924 | 62.484 | +2.479 | +4.290 | 0229bcf97a48 |

eager 新建输出，eager_out 和原例都复用输出。第一行只替换官方原版的运行时和常量前端，设备码保持原版。后两行使用 U19 设备优化。不同表独立交替采样。含 JIT 的时间与纯设备事件、连续提交吞吐分开解读。

| 入口 | 官方旧码节省 µs | 官方 + U19 | 工作区 + U19 |
| --- | --- | --- | --- |
| 原例，显式选项 | 1.720 | 1.700 | 1.649 |
| 命名操作数 | 1.741 | 1.709 | 1.680 |
| 仅位置参数 | 0.389 | 0.490 | 0.589 |
| 直接调用 run | 1.320 | 1.380 | 1.389 |
| 已编译句柄 | 0.600 | 0.570 | 0.380 |

用相同的设备函数和打包元数据重放原版 Python 入口。核对原始模块、编译器和脚本的 SHA-256，并用相同 RUNPATH 生成 C 发射库。每次发射都传本次操作数，核查输出和保护区。下列 v4 对照独立于 v5 的常量修正。

[u33b4p](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4p/data.json) · [u33b4s](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4s/data.json) · [u33b4m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4m/data.json) · [配对计时方法](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/bench.py)

## 3　覆盖与反例

| 问题 | 旧行为 | 本地修正与验证 |
| --- | --- | --- |
| U34　网格代理 | 预热后新增预钩子失效，清缓存仍复用旧核 | 只保留网格入口。两套运行时各修复 3 例。 |
| U35　编译回调 | XPUOptions 缺少 launch_cooperative_grid，显示签名也有误 | 保留通用回调字段，缺省 False。两版各 3 例通过。 |
| U36　常量选核 | 1、1.0、True、正负零及嵌套值发生键冲突 | 用编译期分支输出不同数值。7 例原先各 256/256 错误，现全过。 |
| U37　标量构造 | 独立冷编译的显式 -0.0 仍写出 +0.0 | 保留支持类型的浮点零符号。各 12 组从 2 组通过到全过。 |
| D03　回调网格 | 官方按对象身份而非网格值复用 | 复用工作区已有修复，官方 6 项转为通过。 |

专门构造的 CPU 缓存键差分，每版对比独立冷构造 4,232 次。原版各 2,880 次不一致，修正后均为零。该比例只刻画冲突样例。常量分支和直接写出负零分别验收，避免把语言前端与选核问题混在一起。

[CPU 键值对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/host-keys.json) · [原生旧版](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0n/data.json) · [工作区旧版](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0m/data.json) · [常量原始对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4p/data.json) · [显式负零修正](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5p/data.json) · [测试源](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/test_xpu_jit_launch.py)

### 可比基线与回归

| 构建 | 测试结果 | 范围 | 回执 |
| --- | --- | --- | --- |
| 官方原版 | 72 / 91 | 共同项，排除 8 条新接口检查 | [u33r0n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0n/data.json) |
| 工作区旧包 | 78 / 91 | 同一批共同项 | [u33r0m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0m/data.json) |
| 官方 + v4 | 99 / 99 | 91 条共同项和 8 条新接口检查 | [u33r4n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4n/data.json) |
| 工作区 + v4 | 142 / 142 | 另含 43 条 U19 检查 | [u33r4m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4m/data.json) |
| 官方 + v5 | 111 / 111 | 再加 12 条零符号检查 | [u33r5n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5n/data.json) |
| 官方 + U19 + v5 | 154 / 154 | 含 43 条 U19 检查 | [u33r5s](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5s/data.json) |
| 工作区 + v5 | 154 / 154 | 含 43 条 U19 检查 | [u33r5m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5m/data.json) |
| 官方 + U19，关闭加速 | 111 / 111 | 回退路径，未重复加入 U19 专项 | [u33r5so](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5so/data.json) |
| 工作区，关闭加速 | 111 / 111 | 回退路径，未重复加入 U19 专项 | [u33r5mo](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5mo/data.json) |

v4 是发射、回调和选核修正。v5 在其上修正显式浮点负零常量，是本次安装到工作区的版本。v6 改动一般浮点取负，仅保留实验记录。各行有重叠，不累加成独立测试数。

覆盖静态、列表和回调网格，1 至 3 维，自动调优、直接 run、预热、已编译句柄、异步预热、复用网格、多线程、实卡切流、别名与偏移、全局值变更、不同整数特化、禁用特化、用户指针包装、空钩子、后加钩子、重入和异常。测试中的设备切换为隔离的模拟接收器，隐式分布式句柄顺序由 CPU 模拟 3 次。未做真实跨设备、集体通信、图捕获回放、整模评测或其他架构的验收。

### 两机扩展矩阵

每台各 33 组，每组 393 对，共 25,938 对。各包含 16 个程序，覆盖 FP32、FP16、BF16，分块 256、1024、8192。下表按实际组合列出同步用时的配对节省量。正值表示耗时下降。原例与下表分别统计。

| 算子 | 类型 | 分块 | 调用 | 官方节省 µs（胜出） | 本地节省 µs（胜出） | 参考字节 |
| --- | --- | --- | --- | --- | --- | --- |
| 复制 | float32 | 1024 | 显式选项 | 3.891　(377/393) | 1.821　(385/393) | 一致 |
| 复制 | float32 | 1024 | 命名 | 1.670　(384/393) | 1.710　(387/393) | 一致 |
| 复制 | float32 | 1024 | 位置 | 2.209　(378/393) | 2.730　(377/393) | 一致 |
| 复制 | float32 | 256 | 显式选项 | 5.390　(377/393) | 4.491　(382/393) | 一致 |
| 复制 | float32 | 256 | 命名 | 1.530　(389/393) | 1.570　(385/393) | 一致 |
| 复制 | float32 | 256 | 位置 | 1.689　(382/393) | 1.659　(371/393) | 一致 |
| 复制 | bfloat16 | 256 | SDNN | 4.789　(378/393) | 4.300　(377/393) | 一致 |
| 复制 | float16 | 256 | SDNN | 4.971　(379/393) | 1.619　(383/393) | 一致 |
| 复制 | float32 | 256 | SDNN | 4.849　(379/393) | 4.259　(381/393) | 一致 |
| 复制 | bfloat16 | 8192 | 显式选项 | 1.580　(391/393) | 5.048　(379/393) | 一致 |
| 复制 | float16 | 8192 | 显式选项 | 5.411　(388/393) | 5.890　(381/393) | 一致 |
| 复制 | float32 | 8192 | 显式选项 | 1.650　(383/393) | 1.839　(384/393) | 一致 |
| 复制 | bfloat16 | 8192 | 位置 | 1.591　(374/393) | 2.759　(378/393) | 一致 |
| 复制 | float16 | 8192 | 位置 | 0.491　(368/393) | 0.589　(362/393) | 一致 |
| 复制 | float32 | 8192 | 位置 | 2.179　(376/393) | 2.539　(375/393) | 一致 |
| 掩码取负 | float32 | 1024 | 显式选项 | 4.950　(374/393) | 1.389　(384/393) | 零符号不同 |
| 掩码取负 | float32 | 1024 | 命名 | 5.000　(380/393) | 5.579　(380/393) | 零符号不同 |
| 掩码取负 | float32 | 1024 | 位置 | 0.211　(313/393) | 0.239　(303/393) | 零符号不同 |
| 掩码取负 | float32 | 256 | 显式选项 | 1.359　(386/393) | 3.879　(383/393) | 一致 |
| 掩码取负 | float32 | 256 | 命名 | 4.850　(376/393) | 6.280　(378/393) | 一致 |
| 掩码取负 | float32 | 256 | 位置 | 0.210　(303/393) | 0.339　(330/393) | 一致 |
| 行归约 | float32 | 1024 | 显式选项 | 4.161　(383/393) | 4.549　(379/393) | 一致 |
| 行归约 | float32 | 1024 | 命名 | 1.539　(384/393) | 1.621　(386/393) | 一致 |
| 行归约 | float32 | 1024 | 位置 | 0.491　(311/393) | 0.549　(363/393) | 一致 |
| 行归约 | float32 | 256 | 显式选项 | 5.250　(382/393) | 5.881　(378/393) | 一致 |
| 行归约 | float32 | 256 | 命名 | 1.930　(382/393) | 5.069　(380/393) | 一致 |
| 行归约 | float32 | 256 | 位置 | 0.411　(356/393) | 0.589　(362/393) | 一致 |
| 四指针乘加减 | float32 | 1024 | 显式选项 | 6.660　(374/393) | 6.979　(376/393) | 一致 |
| 四指针乘加减 | float32 | 1024 | 命名 | 2.119　(387/393) | 2.090　(386/393) | 一致 |
| 四指针乘加减 | float32 | 1024 | 位置 | 2.901　(377/393) | 2.080　(379/393) | 一致 |
| 四指针乘加减 | float32 | 256 | 显式选项 | 1.811　(387/393) | 1.820　(384/393) | 一致 |
| 四指针乘加减 | float32 | 256 | 命名 | 2.260　(389/393) | 2.200　(384/393) | 一致 |
| 四指针乘加减 | float32 | 256 | 位置 | 2.869　(377/393) | 3.160　(381/393) | 一致 |

[配对脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/diverse.py) · [官方增量明细](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d5s/data.json) · [工作区明细](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d5m/data.json)

## 4　v5 的覆盖缺口

以下保留 v5 与 v6 的历史对照。[本轮修复、反例与实机验收](U38-U42.html) 已单独更新。

**U38　直接描述符。** 16×128 的连续与带行距视图，三种浮点类型，cluster 和 SDNN。在这两套构建上直接调用 TensorDescriptor.load/store 各 12 项失败，发射改动前后失败阶段一致。cluster 在 ConvertTritonXPUToLLVM 拒绝 tt.descriptor_load。官方 4 个 SDNN 用例在 TritonSDNNLegalize 拒绝，本地 4 个在 ConvertTritonSDNNToLLVM 拒绝，各自还有 2 个在 TritonConvertType 拒绝。沿用 TLE 同步与异步 DMA 时，两边各 16 项全过。官方实际嵌套张量 6 项通过，工作区未验嵌套张量。

[u33s0n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s0n/data.json) · [u33s4n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s4n/data.json) · [u33s0m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s0m/data.json) · [u33s4m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s4m/data.json) · [u33t4n](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t4n/data.json) · [u33t4m](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t4m/data.json)

**U39　掩码取负。** FP32 输入长度 16×1024−13。参考采用同一设备 eager 与 CPU。256 分块出现 neg.f，1024 分块使用以正零为左操作数的 vsub.f.mz.rn。1,092 个零的符号不同，其余值逐位一致。原版、默认、禁用加速三种运行结果一致。v6 试用以负零为左操作数的减法，此例符号差异归零。另测 7 种分块、3 种尾长，含正负零和无穷值，官方从 7/35、本地从 10/35 到两版各 21/35，SDNN 的 14 组仍有差异。实验补丁未纳入默认版。

[256 汇编](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5n/neg256.s) · [1024 汇编](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5n/neg1024.s) · [1024 LLVM](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5n/neg1024.ll) · [原版](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n0n/data.json) · [默认](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5n/data.json) · [实验](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n6n/data.json) · [实验矩阵](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33w6n/data.json) · [v6 相对官方的语义层实验差异，含 U37](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/v6/official.patch)

**U40　SDNN BF16 常量。** 按每次调用的记录更正。旧的分组日志不足以判定退出位置。v5 在两套运行时均能写入正零，负零写成正零，第五次调用填充常量 2 才触发 Unsupported element type。该项保留为失败，未算入 12 组常量修正的通过数。另有 F24 的舍入差异，输入从 −256 到 255，x × a + 1 在 a 为 2、3 时相对 CPU 最近偶数舍入各 128、108 个 BF16 值不同，与截断一致，发射优化开关前后哈希相同。SDNN 的 FP32、FP16、BF16 三个 64³ 整数输入矩阵乘对 CPU FP64 通过。

[单独复现](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4bp/run.log.zst) · [原始退出](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5n/run.log.zst) · [工作区单独复现](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4bl/run.log.zst) · [官方算术对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e4n/data.json) · [工作区算术对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e4l/data.json)

## 5　审核与复现

从项目根目录检查官方补丁。官方工作树保持 c85deb785，工作区已经应用本地增量。官方版补丁包含此前的 D03 测试，U19 设备优化是独立补丁。

~~~bash
python3 scripts/log_archive.py run --log work/2026-12-12/official-issue-pr/causes/u19/tune/u33/recheck-$(date +%s).log -- python3 -B work/2026-12-12/official-issue-pr/causes/u19/tune/u33/audit.py
~~~

受控设备测试使用项目卡位协调器、独立进程和新编译缓存，逐模块核对 SHA-256 后仅替换测试进程的私有副本。核验脚本用 v5 冻结源码、补丁和逐次回执交叉检查模块哈希。设备与主机延迟分别计时。

共回读 81 份设备回执、核对 545 个原始文件摘要，包含失败和中间实验。早期模拟设备测试复用旧代理触及真实发射器，模拟流造成两次测试进程退出，已隔离并完整重跑。首次扩展计时的发射库 RUNPATH 不同，整轮排除。早期常量检查将汇总字段当数据行，已修正并重跑。v1 至 v3、未完成轮及设备编译失败均不混入主结论。

[最终核验](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/verified.json) · [运行时 SHA-256](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/installed.json) · [常量对照 SHA-256](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/signed-installed.json) · [核验脚本](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/audit.py) · [历史冻结](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/baseline.json) · [复测入口](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/launch.py) · [回归测试入口](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/regress.py) · [旧代理模拟进程中断](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0c/run.log.zst) · [发射库路径对照](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d4l/run.log.zst)

### 运行清单

| 运行 | 构建 | 卡号 | 退出码 | 文件 | 用途 | 回执 |
| --- | --- | --- | --- | --- | --- | --- |
| u33b1a | runtime-sig3 | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b1a/receipt.json) |
| u33b1l | runtime-loc5 | 4 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b1l/receipt.json) |
| u33b2a | runtime-sig3 | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b2a/receipt.json) |
| u33b2l | runtime-loc5 | 4 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b2l/receipt.json) |
| u33b3a | runtime-sig3 | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b3a/receipt.json) |
| u33b3l | runtime-loc5 | 4 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b3l/receipt.json) |
| u33b3n | runtime | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b3n/receipt.json) |
| u33b3s | runtime-sig3 | 4 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b3s/receipt.json) |
| u33b4a | runtime-sig3 | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4a/receipt.json) |
| u33b4l | runtime-loc5 | 4 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4l/receipt.json) |
| u33b4m | runtime-loc5 | 4 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4m/receipt.json) |
| u33b4n | runtime | 6 | 0 | 6 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4n/receipt.json) |
| u33b4p | runtime | 6 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4p/receipt.json) |
| u33b4s | runtime-sig3 | 6 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b4s/receipt.json) |
| u33b5m | runtime-loc5 | 4 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5m/receipt.json) |
| u33b5p | runtime | 6 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5p/receipt.json) |
| u33b5s | runtime-sig3 | 6 | 0 | 6 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33b5s/receipt.json) |
| u33d4a | runtime-sig3 | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d4a/receipt.json) |
| u33d4l | runtime-loc5 | 4 | 0 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d4l/receipt.json) |
| u33d4m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d4m/receipt.json) |
| u33d5m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d5m/receipt.json) |
| u33d5s | runtime-sig3 | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33d5s/receipt.json) |
| u33e0a | runtime-sig3 | 6 | 0 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e0a/receipt.json) |
| u33e0b | runtime-sig3 | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e0b/receipt.json) |
| u33e0l | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e0l/receipt.json) |
| u33e0n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e0n/receipt.json) |
| u33e3a | runtime-sig3 | 6 | 0 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e3a/receipt.json) |
| u33e3l | runtime-loc5 | 4 | 0 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e3l/receipt.json) |
| u33e4a | runtime-sig3 | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e4a/receipt.json) |
| u33e4l | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e4l/receipt.json) |
| u33e4n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33e4n/receipt.json) |
| u33n0m | runtime-loc5 | 4 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n0m/receipt.json) |
| u33n0n | runtime | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n0n/receipt.json) |
| u33n5m | runtime-loc5 | 4 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5m/receipt.json) |
| u33n5n | runtime | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n5n/receipt.json) |
| u33n6m | runtime-loc5 | 4 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n6m/receipt.json) |
| u33n6n | runtime | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33n6n/receipt.json) |
| u33r0a | runtime-sig3 | 6 | 1 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0a/receipt.json) |
| u33r0b | runtime-sig3 | 6 | 1 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0b/receipt.json) |
| u33r0c | runtime | 6 | 1 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0c/receipt.json) |
| u33r0l | runtime-loc5 | 4 | 1 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0l/receipt.json) |
| u33r0m | runtime-loc5 | 4 | 1 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0m/receipt.json) |
| u33r0n | runtime | 6 | 1 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r0n/receipt.json) |
| u33r2a | runtime-sig3 | 6 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r2a/receipt.json) |
| u33r2l | runtime-loc5 | 4 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r2l/receipt.json) |
| u33r3a | runtime-sig3 | 6 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r3a/receipt.json) |
| u33r3ab | runtime-sig3 | 6 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r3ab/receipt.json) |
| u33r3l | runtime-loc5 | 4 | 1 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r3l/receipt.json) |
| u33r3lb | runtime-loc5 | 4 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r3lb/receipt.json) |
| u33r4a | runtime-sig3 | 6 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4a/receipt.json) |
| u33r4l | runtime-loc5 | 4 | 0 | 9 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4l/receipt.json) |
| u33r4m | runtime-loc5 | 4 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4m/receipt.json) |
| u33r4mo | runtime-loc5 | 4 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4mo/receipt.json) |
| u33r4n | runtime | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4n/receipt.json) |
| u33r4off | runtime | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4off/receipt.json) |
| u33r4s | runtime-sig3 | 6 | 0 | 9 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r4s/receipt.json) |
| u33r5m | runtime-loc5 | 4 | 0 | 10 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5m/receipt.json) |
| u33r5mo | runtime-loc5 | 4 | 0 | 10 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5mo/receipt.json) |
| u33r5n | runtime | 6 | 0 | 10 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5n/receipt.json) |
| u33r5s | runtime-sig3 | 6 | 0 | 10 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5s/receipt.json) |
| u33r5so | runtime-sig3 | 6 | 0 | 10 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33r5so/receipt.json) |
| u33s0m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s0m/receipt.json) |
| u33s0n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s0n/receipt.json) |
| u33s4m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s4m/receipt.json) |
| u33s4n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33s4n/receipt.json) |
| u33t0m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t0m/receipt.json) |
| u33t0n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t0n/receipt.json) |
| u33t4m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t4m/receipt.json) |
| u33t4n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33t4n/receipt.json) |
| u33w4m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33w4m/receipt.json) |
| u33w4n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33w4n/receipt.json) |
| u33w6m | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33w6m/receipt.json) |
| u33w6n | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33w6n/receipt.json) |
| u33z4bl | runtime-loc5 | 4 | 1 | 4 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4bl/receipt.json) |
| u33z4bp | runtime | 6 | 1 | 4 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4bp/receipt.json) |
| u33z4l | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4l/receipt.json) |
| u33z4p | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z4p/receipt.json) |
| u33z5l | runtime-loc5 | 4 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5l/receipt.json) |
| u33z5m | runtime-loc5 | 4 | 1 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5m/receipt.json) |
| u33z5n | runtime | 6 | 1 | 5 | 开发与排除记录 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5n/receipt.json) |
| u33z5p | runtime | 6 | 0 | 5 | 核验或反例 | [回执](../../../work/2026-12-12/official-issue-pr/causes/u19/tune/u33/runs/u33z5p/receipt.json) |
