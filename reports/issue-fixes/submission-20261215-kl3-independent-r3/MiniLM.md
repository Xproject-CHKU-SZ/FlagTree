# MiniLM 原模型回放

使用 20261119 批次的 sentence-transformers/all-MiniLM-L6-v2，修订 `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`，MTEB 2.23.0，F06 源码快照 `late`。评测配置摘要为 `4ca05907fd3c8ac744cd0f727a3d40d63402ca0986173b65e032f0999371052c`，策略中的 A100 结果仓库版本为 `6162495c772db070c00f40d007dfbae754c1e898`。回放在取得八种输入后提前停止。没有完整任务、主指标得分、FP16 对照或 A100 验收，不从失败清单扣除模型。

```mermaid
flowchart LR
 A[同修订原始批次] --> B[官方裸基线]
 B --> C[8 个输入均先遇到 xpu86]
 A --> D[官方基线加 U12]
 D --> E[原计时首批输出被拒]
 D --> F[错误分块增加计时惩罚]
 F --> G[最终输出 8/8]
 A --> H[历史运行库]
 H --> I[短输入最终输出 4/4]
 H --> J[长输入 4 次展开失败]
```

| 归档标签 | 实际运行路径 | 判读 |
|---|---|---|
| recheck-official-1215 和 recheck-raw-1215 | 官方 c4133920e，分别为八个输入和首批 | llc 无法识别 xpu86。尚未进入目标双归约 |
| recheck-u12-1215 | 启动时缺 runtime-U12 下的 jit.py | 无结果，保留失败日志 |
| recheck-raw-u12-1215 | 加 U12，不惩罚错误分块，仅 16×18 | 公开输出校验失败。不能将全部误差归于一个候选 |
| recheck-u12b-1215 | 加 U12，错误分块的计时增加 1e5 | 7 个 inductor_p800_tuned，2×8 走 inductor_native。最终输出超差 0，最大绝对差约 8.53e-6 |
| recheck-history-1215 | 历史 c85deb785 运行库，同一 late 源码和计时惩罚 | 3 个 tuned、1 个 native 通过。另 4 个失败。input.json 顶层 version 指向本次审核基线，运行库按 runtime.revision 和结果 revision 识别 |

## M158 的候选反例

在 _row_host_bench 取本次计算实际使用的 FP32 值和 int64 掩码。相同操作数复算 P800 eager FP32，分子按 abs(差值) > 0.0003 + 0.0003 × abs(参考值) 统计，分母逐项比较。另列 CPU FP64 复算，两种参照的计数一致。两版的短输入操作数和候选输出摘要均一致。

| 输入 | XBLOCK 128 分子超差 | 分母错误 | XBLOCK 32 两项 |
|---|---:|---:|---|
| 16×18 | 2835 | 2880 | 均为 0 |
| 16×16 | 0 | 0 | 均为 0 |
| 16×13 | 2455 | 2496 | 均为 0 |
| 2×8 | 0 | 0 | 均为 0 |

实测已复现分块错误。U12 修正目标选择，计时惩罚改变候选选择，两者都不能证明 128 行核已修复。合成输入未复现，不能代替原模型。完整输出以回执内独立的 P800 eager FP32 模型结果判读。

## M159 原长输入的实际选路

~~~mermaid
flowchart LR
 I[同一批原始长输入] --> O[历史库 16 × 32]
 O --> E[展开阶段中止]
 I --> N[当前 U12 树 64 × 64]
 N --> F[一个融合核内两次求和]
 F --> P[4 组公开输出均通过]
 T[历史 8 份 TTIR] --> R[两套重建环境]
 R --> Q[逐阶段 IR 和最终产物均相同]
~~~

四组输入的三个张量摘要和独立 eager FP32 输出摘要均与历史长输入一致。首轮 route1 在记录自检时间时缺少 datetime 导入，模型记录为零。route2 修复采集器后，前后自检均为 2080。直接检查 [加载库及输入](evidence/minilm/route2/input.json)、[实际发射记录](evidence/minilm/route2/u12_tiles.json)、[逐长度证据](evidence/remaining/M159.json) 与 [两次运行原件](evidence/remaining/routes.zip)。

| 输入 | XBLOCK × R0_BLOCK | 融合核后缀 | xpubin SHA-256 前 12 位 | FP32 最大绝对差 | 超差 |
|---|---|---|---|---|---|
| 16×151 | 64 × 64 | _3 | `8a1b1e505dbd` | 4.47e-08 | 0/6144 |
| 16×119 | 64 × 64 | _4 | `0281d8b870fb` | 5.96e-08 | 0/6144 |
| 16×164 | 64 × 64 | _3 | `f2d73ae6d4de` | 5.96e-08 | 0/6144 |
| 16×112 | 64 × 64 | _4 | `1ab1f26bb15c` | 5.96e-08 | 0/6144 |

四组均走 inductor_p800_tuned，16 warps、1 stage。实际包装函数中只有一次 `triton_red_fused__to_copy_expand_mul_sum_unsqueeze_3/4.run` 调用，生成 TTIR、TTXIR、ELF 与 xpubin。核源码内两个 tl.sum 同时计算分子和分母。wrapper 和 tuner 是同一次发射的两层记录。未见独立 aten.sum，包装函数中的 FX 注释不计调用。监测前后输出逐位一致。计时钩子的 tiles 为空，以上选路来自同步回放跟踪。此处没有完整任务得分。

### 为什么暂缓 Issue

历史报错为 `cannot narrow hoisted operand #0`，候选是 16 × 32。当前是同一池化语义的融合路径，四组 TTIR、ELF 与 xpubin 摘要均不同于历史分块的离线产物。历史候选在编译阶段已中止，未产出可执行的历史二进制。历史融合 LayerNorm 的 TTIR 只作离线对照。保留[待复核稿](review/M159-issue.md)，待取得历史原库或同分块可复现的当前反例。

### 同一份失败 IR

从历史日志按行取出四种长度各一份 LayerNorm 与一份池化 TTIR。诊断中候选参数均为 XBLOCK=16、R0_BLOCK=32。见 [原文位置与哈希](evidence/remaining/extracted.json)、[按长度核对](evidence/remaining/M159.json) 和 [可运行附件](repro/M159-repro.zip)。

| 长度 | 历史融合候选 | 原始 IR 离线生成 | 旧 U12 最终输出 | 本轮实际分块、选核与绕行 |
|---|---|---|---|---|
| 151 | 展开失败 | 两种重建环境均 2/2 | 通过 | 64 × 64，双归约融合发射 |
| 119 | 展开失败 | 两种重建环境均 2/2 | 通过 | 64 × 64，双归约融合发射 |
| 164 | 展开失败 | 两种重建环境均 2/2 | 通过 | 64 × 64，双归约融合发射 |
| 112 | 展开失败 | 两种重建环境均 2/2 | 通过 | 64 × 64，双归约融合发射 |

历史二进制 SHA-256 为 41b3428667a08ee0d8ed69c2e6057d0629e9da5d0f50def1d4c00a6032b7c489。检索 [337 份本地库](evidence/remaining/libs.json) 未命中。以 c85deb785 重建的原生库和官方基线加 U12 的原生库哈希相同，均为 6d0c650dfcef7b4138d63577fc3adfc7055ec999bee048cccbd230dae143c2de。此处只有源码版本对照，无法回放历史二进制的真实差异。

各树解压到不同空目录，设置独立 TRITON_CACHE_DIR，依次执行 python3 replay159.py 和 python3 full159.py。前者按记录管线逐阶段校验至 UnrollControl，后者直接指定 KL3、4 warps、1 stage 并开启 debug。8 份输入各 32 个阶段的快照摘要与基线也一致，最终 ELF、xpubin 两端逐份相同。详见 [旧提交重建](evidence/remaining/history/m159b/stages.json) 与 [U12](evidence/pr-verification/U12/m159b/stages.json)。直接编译不会执行模型选路。当前选路见上表。没有新的整模精度结论。

## 复核与复现

解压 [池化附件](repro/pool-repro.zip)，运行 `python3 check_minilm.py` 核验五份有结果的回执、输入和分块计数。原回放分别见 [首批](evidence/minilm/raw-u12-replay.py)、[惩罚版](evidence/minilm/u12b-replay.py)、[历史库](evidence/minilm/history-replay.py)。这些脚本由原审计环境加载，离线核验无需访问模型库。

原模型输入、audit.zip、worker 参数和运行库指纹在项目下 `review-local/f06-all-models-20261119/results/minilm-f38-whole-20261213/recheck-*/`。按 [回收记录](evidence/recovery.json) 核对原压缩包和日志。仅在原环境空闲、持有租约且原生自检通过后，在各自全新解压目录按 input.json 的 group 运行原 worker。历史库用 `python3 -Bu worker.py localdriver_tiles "$CARD"`，加 U12 用 `python3 -Bu worker.py u12_tiles "$CARD"`，原版用 `python3 -Bu worker.py official_tiles "$CARD"`。各组依赖各自的 policy、运行库、模型与离线数据缓存。以 rows 和 rejected 判读，退出码 0 只说明回放进程完成。
