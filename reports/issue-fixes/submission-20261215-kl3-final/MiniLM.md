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

## M159 的历史边界

16×151、16×119、16×164、16×112 在历史运行库的 UnrollControl 报 `cannot narrow hoisted operand #0`。基线加 U12 后，这四例最终输出通过，tiles 数组为空。没有足够证据确认同一融合核被执行，尚缺同一份失败 IR 的前后对照。保留 [待复核稿](review/M159-issue.md)。

## 复核与复现

解压 [池化附件](repro/pool-repro.zip)，运行 `python3 check_minilm.py` 核验五份有结果的回执、输入和分块计数。原回放分别见 [首批](evidence/minilm/raw-u12-replay.py)、[惩罚版](evidence/minilm/u12b-replay.py)、[历史库](evidence/minilm/history-replay.py)。这些脚本由原审计环境加载，离线核验无需访问模型库。

原模型输入、audit.zip、worker 参数和运行库指纹在项目下 `review-local/f06-all-models-20261119/results/minilm-f38-whole-20261213/recheck-*/`。按 [回收记录](evidence/recovery.json) 核对原压缩包和日志。仅在原环境空闲、持有租约且原生自检通过后，在各自全新解压目录按 input.json 的 group 运行原 worker。历史库用 `python3 -Bu worker.py localdriver_tiles "$CARD"`，加 U12 用 `python3 -Bu worker.py u12_tiles "$CARD"`，原版用 `python3 -Bu worker.py official_tiles "$CARD"`。各组依赖各自的 policy、运行库、模型与离线数据缓存。以 rows 和 rejected 判读，退出码 0 只说明回放进程完成。
