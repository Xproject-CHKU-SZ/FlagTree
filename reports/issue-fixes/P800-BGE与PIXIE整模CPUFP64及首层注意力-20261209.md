# BGE 和 PIXIE 的原输入 CPU FP64 复核

两款模型均使用 20261119 的 64 条文本、原权重、原注意力配置和 FP32 执行设置。旧 CPU 记录和本轮记录的 `input_manifest` 内容逐项相同。用带空格的 JSON 编码所得 SHA-256 为 `e4de447e88d6…`，紧凑编码为 `44c14d6a714a…`。重新运行原 CPU 参考入口并保存完整 FP64 输出；BGE 记录了 2,811 次 FP64 派发，PIXIE 记录了 2,727 次。PIXIE 用已验证可正确加载发布者稀疏编码器和原 eager 注意力的 `cec2e4f62c02` 入口。[BGE 输入与参考](../../work/2026-12-09/issue-coverage/memory/fp64/bge/provenance.json) · [PIXIE 输入与参考](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/provenance.json)

## 整模的 eager 误差门槛

以每个模型的同输入 P800 eager 构造 `w = max(abs(eager − ref) / (1 + abs(ref)))`，其中 `ref` 为 CPU FP64。表中超差数统计归一化误差严格大于此模型 `w` 的 F06 输出元素。任务得分仍按 A100 的任务协议单独验收。

| 模型及运行 | eager 的 w | F06 最大归一化误差 | F06 最大绝对差 | F06 均方根误差 | F06 超过 w |
| --- | ---: | ---: | ---: | ---: | ---: |
| BAAI/bge-m3，coverage8 | 8.82541e-7 | 2.87322e-4 | 3.07211e-4 | 2.43003e-5 | 62,664 / 65,536 |
| BAAI/bge-m3，coverage7 | 8.82541e-7 | 2.85008e-4 | 3.04737e-4 | 2.39539e-5 | 62,597 / 65,536 |
| BAAI/bge-m3，历史 gelufp32.15 | 8.82541e-7 | 2.87322e-4 | 3.07211e-4 | 2.43003e-05 | 62,664 / 65,536 |
| telepix/PIXIE-Splade-Preview，coverage8 同包回放 | 1.60589e-5 | 1.98086e-5 | 2.08852e-5 | 1.66801e-7 | 2 / 3,200,000 |
| telepix/PIXIE-Splade-Preview，coverage7 | 1.60589e-5 | 1.31304e-5 | 1.44975e-5 | 1.64622e-7 | 0 / 3,200,000 |

coverage7 与 coverage6 的两款模型各自复现相同的 F06 输出哈希。两版 BGE 的 P800 eager 输出均与历史 .15 的 eager 张量逐位相同；.15 的 F06 输出为 `2c1660e9591a…`，coverage7 为 `7bf2b1a0e3e7…`。PIXIE 的 16,326 项 COO 索引、顺序与 CPU FP64 一致。BGE 在第 46 条样本（从零计数）、特征 967 的最大归一化误差对应 F06 值 0.0689179003、CPU FP64 值 0.0692226375。[BGE 最终包](../../work/2026-12-09/issue-coverage/memory/fp64/bge/735b45fb22ac.json) · [BGE 历史 .15](../../work/2026-12-09/issue-coverage/memory/fp64/bge/gelufp32.15.json) · [PIXIE 最终包](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/735b45fb22ac.json)

coverage7 的正式完整任务中，BGE 得分 0.61348，A100 关闭 FlagGems 得分 0.62086，相对差 1.18867%，通过 5% 阈值。PIXIE 得分 0.37635；同批 A100 基准为空，正式分数不可比。[BGE 任务回执](../../work/2026-12-09/issue-coverage/device/1796803677105515676-bge-735b45fb22ac/verification.json) · [PIXIE 任务回执](../../work/2026-12-09/issue-coverage/device/1796803677120258114-pixie-735b45fb22ac/verification.json)

## BGE 首个已定位的差异

```mermaid
flowchart LR
    A[相同输入和权重] --> B[词嵌入、位置、LayerNorm、Q/K/V 与掩码]
    B --> E[P800 eager 显式注意力]
    B --> F[P800 原生 efficient SDPA]
    B --> R[CPU FP64 注意力参考]
    E --> C[逐项核对首层 context]
    F --> C
    R --> C
```

原 FX 与入选同类包装器的逐层对照表明，在首个长序列编码器内，embedding、位置 ID 与嵌入、初始 LayerNorm、三个投影及掩码的十个上游检查点与 P800 eager 逐位一致。首个出现差异的检查点是其后的 attention context。固定来自发布者真实前向的 Q/K/V 和加性掩码，按原形状 `[32,16,195,64]`，对 CPU 用双精度计算 `softmax((Q @ Kᵀ)/8 + mask) @ V`。P800 显式计算与发布者 eager 首层输出逐位一致。[上游检查点](../../work/2026-12-09/issue-coverage/rejected/1796800415193573919-dataflow5/first-layer.json) · [实际操作数和 FP64 参考](../../work/2026-12-09/issue-coverage/memory/fp64/bge/first-fp64.json)

| 首层的 6,389,760 个 context 值 | 最大绝对差 | 最大归一化误差 | 均方根误差 |
| --- | ---: | ---: | ---: |
| P800 eager 显式注意力对 CPU FP64 | 4.38443e-6 | 3.35083e-6 | 2.14802e-7 |
| P800 efficient SDPA 对 CPU FP64 | 3.39821e-3 | 1.97502e-3 | 1.47705e-4 |

按这个算子自身的 eager 门槛，efficient SDPA 有 5,794,631 个首层 context 值超差。单独取 CLS 再以 CLS 自身 eager 门槛衡量，28,455 / 32,768 项超差。二者在固定 FP32 输入上已有差异，之后的层接收了带偏差的结果。下节的同图替换量化了这次选路对整模最终输出的影响。

原 tokenizer 在 64 条文本内按长度分批；eager 的 NumPy 快速排序与编译路径的 Torch 排序对等长文本的排序不同。两路首批的 32 条文本集合相同，在 CPU 按各自排序重新生成 input_ids 和 mask，四个哈希均逐字节对应原记录。将实测 Q/K/V、mask 调整为旧编译图精确的行序与输入步幅，在 P800 单独再运行两种 attention，各自全部 6,389,760 个结果与原行序重排后逐位相同。[分批和排列](../../work/2026-12-09/issue-coverage/memory/fp64/bge/order.json) · [重排后的实机对照](../../work/2026-12-09/issue-coverage/memory/fp64/bge/ordered-verification.json)

coverage7 选用 `inductor_p800_tuned`。长短两图各 24 层，实发同一厂商 attention 镜像 `c1ead45e0d5d…` 共 48 次；历史 .15 同样发射 48 次，同轮 eager 为 0 次。解出的厂商符号为 `flash_attention_fwd_2_sdnn_two_layer_loop_in_q_alibi_bias<float,float,float,tfloat32,float,float>`。符号与实测共同确定了产生首层偏差的后端，内部每条算术指令的舍入误差尚未单独测量。[coverage7 实发与正式任务](../../work/2026-12-09/issue-coverage/device/1796803677105515676-bge-735b45fb22ac/verification.json) · [历史 .15 实发](../../work/2026-12-09/restore-gelufp32-15/device/1796788037530864068-8536e890bd3b/machine-comparison.json)

## BGE coverage7 获选图中只替换注意力

在物理卡 6 用 coverage7 的正常入口重新选优，入选路径为 `inductor_p800_tuned`。原 64 条文本经过 195 和 34 token 两个编码器图，每图各调用 24 次 efficient SDPA。实施对照前已核对入选图和 eager 的 65,536 项输出哈希，分别与 coverage7 初次记录完全一致。仅在原包装器内切换这 24 或 48 次调用，使用相同 Q/K/V、掩码和缩放，按显式 FP32 执行，再还原原调用所需的输出步幅。其余层都执行同一份图。在同进程对五种路径交错各计时 25 次，计时窗口通过 27 次设备占用检查。[同图干预和原始计时](../../work/2026-12-09/issue-coverage/memory/fp64/bge/attention-intervention/1796804645225168536/results.json) · [计时窗口](../../work/2026-12-09/issue-coverage/memory/fp64/bge/attention-intervention/1796804645225168536/window-0.verdict)

| 运行方式 | 超出同一整模 eager 门槛的元素数 / 65,536 | 对 CPU FP64 的均方根误差 | 整模中位时间 | 相对入选图的成对耗时差中位数 |
| --- | ---: | ---: | ---: | ---: |
| coverage7 入选图 | 62,597 | 2.39539e-5 | 90.255 ms | — |
| 仅长序列的 24 次用显式注意力 | 30,977 | 9.77541e-6 | 110.275 ms | +20.166 ms |
| 仅短序列的 24 次用显式注意力 | 31,623 | 2.18686e-5 | 91.031 ms | +0.748 ms |
| 两图的 48 次均用显式注意力 | 3 | 8.15002e-8 | 111.383 ms | +21.106 ms |
| P800 eager | 0 | 8.00579e-8 | 140.866 ms | +50.607 ms |

全替后，超出 CPU FP64 诊断门槛的元素减少 62,594 个，均方根误差下降约 294 倍。残余 3 项均位于从零计数的样本 42，特征 169、206、359，归一化误差分别为 eager 门槛的 1.219、1.048 和 1.020 倍。这组干预定位到原始 62,597 项超差的主要来源。剩余 3 项的具体来源仍待逐层区分。四种编译执行在原独立 FP32 输出检查下均为 0 / 65,536 超差。这次干预只测原输入的前向，正式任务得分仍对应上文原入选路径。[残余三项](../../work/2026-12-09/issue-coverage/memory/fp64/bge/attention-intervention/1796804645225168536/remaining.json)

## BGE coverage8 与此前干预的可比性

coverage8 首次 BGE 的原 64 条前向对独立 FP32 的全部 65,536 项通过，同轮交错中位时间为 F06 90.567 ms、eager 142.809 ms。完整评测走到另一输入形状时，候选首次输出检查有 8,178 / 16,384 项超出原容差，最大绝对差 0.789982，本轮未产生任务得分。[coverage8 的任务回执](../../work/2026-12-09/issue-coverage/device/1796805514302554332-bge-f2468c8ef394/verification.json)

coverage8 重新选择 `inductor_p800_tuned`，完整公开输出 SHA-256 为 `2c1660e9591a…`，与历史 .15 以及此前直接指定 tuned 的隔离回放逐位相同。原始 eager 哈希仍为 `188fd94499a7…`。相对同一 CPU FP64 门槛，coverage8 为 62,664 / 65,536 超差，最大绝对误差 3.07211e-4，最差归一化位置是样本 46、特征 967。[coverage8 的 FP64 回执](../../work/2026-12-09/issue-coverage/memory/fp64/bge/f2468c8ef394.json)

进一步核对两份入选编码器的实际生成代码，195 和 34 token 的包装器与上述隔离回放各自具有完全相同的 `call` 函数语法树；模块的 20 和 19 项顶层赋值也分别相同。同一份程序的已有实测中，原图 62,664 项超差，仅替长图 24 次后为 31,019，仅替短图 24 次后为 31,658，全部 48 次改用显式 FP32 注意力后为 13，均方根误差降到 8.58178e-8，最大归一化误差降到 1.18729e-6。这组干预留存了全部 65,536 项比较的统计；当时因其哈希与 coverage7 的普通选优路线不同，比较在计时前停止。上节的 21.106 ms 是 coverage7 普通选优图的配对耗时增量。[生成代码比对](../../work/2026-12-09/issue-coverage/memory/fp64/bge/coverage8-wrappers.json) · [同图原始干预回执](../../work/2026-12-09/issue-coverage/memory/fp64/bge/attention-intervention/1796804416360402974/results.json)

## PIXIE coverage8 的两处轻微越界

物理卡 6 的 coverage8 使用同一批 64 条原文本、权重和配置，正常选择 `inductor_p800_row_producers`。本轮 eager 与 F06 均记录了全部 16,326 项 COO 坐标和浮点值各自的哈希。这四个哈希与留存完整张量的 coverage3 一次、coverage4 三次同输入复测一致。用匹配的完整张量重新计算 CPU FP64 比较，原始整模 3,200,000 个元素中 2 个超过 eager 的门槛。全部坐标及顺序与 CPU FP64 一致。[coverage8 同包前向](../../work/2026-12-09/issue-coverage/pixie-coverage8-paired/1796805789535960793-card6/coverage8/receipt.json) · [哈希对齐及 FP64 回执](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/f2468c8ef394-paired.json)

| 样本、词表下标（从零计数）| CPU FP64 | P800 eager | coverage8 | 归一化误差 | 倍于该模型 eager 门槛 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42，32017 | 0.0391806091 | 0.0391639210 | 0.0391600244 | 1.9808623e-5 | 1.2335 |
| 55，34781 | 0.1406681004 | 0.1406840682 | 0.1406889856 | 1.8309630e-5 | 1.1402 |

更早的 coverage2 普通 tuned 路径已在这两个词项上越界；coverage6 与 coverage7 选择的原生 Inductor 路径，对这两处的归一化误差分别为 3.93139e-6、4.64517e-6。coverage4 上已有的单因素试验在同一份词表 logits 上独立切换 230 token 和 40 token 的词表池化，原池化、仅长序列替换、仅短序列替换及全部替换，都生成了与本次 coverage8 一致的全量输出哈希。因此两处差异早于本轮的池化合并和行 softmax 选路；首个引入微差的算子尚未通过同操作数逐层对照确定。[按历史前向逐项比较](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/coverage8-history.json) · [池化单因素试验](../../work/2026-12-09/issue-coverage/memory/pixie-rows/pool-ab/1796801895048881487/results.json)

coverage8 的首轮卡 5 也选中行融合，完成了 3,200,000 项公开前向对独立 FP32 的核对。冻结运行器随后在保存路由审计时退出，未写出该轮张量或任务得分。上表的 coverage8 数值来自卡 6 的独立同配置回放；20261119 的 PIXIE A100 得分为空。[原卡 5 的前向回执](../../work/2026-12-09/issue-coverage/device/1796805397680900657-pixie-f2468c8ef394/receipt.json) · [上次完整任务与冻结 A100 基线](../../work/2026-12-09/issue-coverage/device/1796803677120258114-pixie-735b45fb22ac/verification.json)

## coverage9 与 D05 原生库的同批复核

固定 Python wheel `13fbd5e491ce`，按原模型修订、64 条文本和原注意力配置对实际选中路径归档。从两次独立前向的公开张量读取 CPU FP64 数值；每份回执保存独立参考、eager 和 F06 的哈希。BGE 的整批张量保持与历史 `.15` 逐位相同。PIXIE 两轮最终浮点张量哈希有差异，超出门槛的位置和这两项的值相同。

| 原生库 | 模型 | eager 门槛 w | F06 超差数 / 公开浮点数 | F06 最大归一化差 | F06 RMSE |
|---|---|---:|---:|---:|---:|
| `00bbfc389bcb` | BGE-M3 | 8.82540704e-7 | 62,664 / 65,536 | 2.87321650e-4 | 2.43003065e-5 |
| `d7f71324e1e2` | BGE-M3 | 8.82540704e-7 | 62,664 / 65,536 | 2.87321650e-4 | 2.43003065e-5 |
| `00bbfc389bcb` | PIXIE | 1.60588865e-5 | 2 / 3,200,000 | 1.98086231e-5 | 1.68953830e-7 |
| `d7f71324e1e2` | PIXIE | 1.60588865e-5 | 2 / 3,200,000 | 1.98086231e-5 | 1.66801411e-07 |

PIXIE 两次的全部 16,326 个 COO 坐标均与 CPU 同序；其共性越界位置为零基索引 `[42,32017]` 和 `[55,34781]`。前者的归一化差为 1.98086231e-5，后者为 1.83096296e-5。此前对几个历史包的同输入回放也观察到这两处差异，首个引入微差的算子仍待同一操作数逐层确认。完整任务按同批 A100 得分独立计算。 [BGE，原库](../../work/2026-12-09/issue-coverage/memory/fp64/bge/13fbd5e491ce.json) · [BGE，D05 原生库](../../work/2026-12-09/issue-coverage/memory/fp64/bge/13fbd5e491ce-d7f71324e1e2.json) · [PIXIE，原库](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/13fbd5e491ce.json) · [PIXIE，D05 原生库](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/13fbd5e491ce-d7f71324e1e2.json) · [历史同输入位置核对](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/coverage8-history.json)

## 最终原生库 c7165486e621

使用最终编译器在原物理卡上重新执行两款模型的整批公开前向，分别读取本轮归档，复用同模型修订、配置和输入的 CPU FP64 张量。

| 模型 | eager 门槛 w | F06 超差数 | 最大绝对差 | F06 RMSE | 公开输出哈希前缀 |
|---|---:|---:|---:|---:|---|
| BAAI/bge-m3 | 8.825407041e-07 | 62,664 / 65,536 | 3.072108125e-04 | 2.430030653e-05 | `2c1660e9591a` |
| telepix/PIXIE-Splade-Preview | 1.605888646e-05 | 2 / 3,200,000 | 2.088521046e-05 | 1.668014108e-07 | `6d6e5f07b959` |

PIXIE 的有序 16,326 个稀疏坐标及 coalesced 状态与参考一致。本次仍是第 42 条样本第 32,017 维和第 55 条样本第 34,781 维越过 eager 门槛（零基）。BGE 的 65,536 项 F06 浮点输出与先前同配置的历史选路逐位相同。 [BGE 最终张量复核](../../work/2026-12-09/issue-coverage/memory/fp64/bge/13fbd5e491ce-c7165486e621.json) · [PIXIE 最终张量复核](../../work/2026-12-09/issue-coverage/memory/fp64/pixie/13fbd5e491ce-c7165486e621.json)
