# F06 在 Inductor Scheduler 中选择逐点融合候选

2026-12-12 · FlagTree 本地工作区 · P800 静态 FP32 推理

**MiniLM 实测没有稳定加速。** 新版让两种不同的可执行方案进入计时，最终仍选中和旧版相同的 `fused/single`。两版输出逐位一致。首次调用多用 3.55 秒，主要新增工作是构建和比较候选。

## 融合决策的位置

```mermaid
flowchart TD
  A[模型与 Dynamo FX] --> B[AOTAutograd 功能化 ATen 图]
  B --> C{涉及 P800 专用模板吗}
  C -->|是| D[保留行规约、索引和投影候选]
  C -->|否| E[保留普通 ATen 和共享读者]
  D --> F[Inductor IR]
  E --> F
  F --> G[Scheduler 判定合法候选并按原生分数排序]
  G --> H[仅在同分时优先只有一个真实读者的中间缓冲区]
  H --> I[生成各方案并按执行代码去重]
  I --> J[校验输出与布局后同卡计时]
```

旧版的全局路径已经过 Inductor IR 和 Scheduler。问题在于一些本可交给 Scheduler 的逐点算子提前在 FX 中被替换，多个原生视图读者还可能触发强制物化。

- [FX 候选生成](../../python/triton/experimental/graph_fusion/_p800_global_fusion.py#L65) 只为实际涉及行规约和索引模板的表达式保留搜索。纯逐点分支及原生视图读者交给 Inductor。专用块经过切片或置换取数时，沿视图反查共享源。保留已有的存储契约检查。
- [Scheduler 排序](../../python/triton/experimental/graph_fusion/_engine_runtime.py#L343) 委托当前 `V.choices`，由原生 Scheduler 完成合法性检查。只认真实的 `MemoryDep`。模板、别名、写入、弱依赖及多读者没有加分。计数记录打分次数，不代表最终融合次数。
- [方案比较](../../python/triton/experimental/graph_fusion/_engine_runtime.py#L379) 在没有专用块时跳过与本地放置相同的物化副本。允许无输入写入的 `linear_epilogue` 和 `clamp_min` 重复执行。厂商尾处理依然没有跨流移动权限。原地操作、随机输出和有副作用的图仍受回放限制。
- 作用范围为 F06 的 `global` 子图调度。纯物理调度不安装新排序器。M58 并发修正在最终 A/B 的两侧相同，另见 [作用域验证](P800-Scheduler接入与M58并发作用域-20261212.md)。

## 同卡对照

使用项目四机调度器，按禁卡规则、比较锁、设备打开状态和原生健康检查选择一张 P800 的物理卡 4。只测试 `sentence-transformers/all-MiniLM-L6-v2`，修订 `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`。Torch 2.9.0+cu129、Triton 3.6.0、Transformers 4.44.2、Sentence Transformers 3.0.0。

固定 10 条输入，分词后形状为 10 × 54。前向覆盖六层 BERT、掩码平均池化、L2 归一化。使用 F06 的厂商 Linear 捕获和 `_tuned_compiler(subgraph_schedule='global')`，固定全图和 FP32。各进程从相同检查点单独加载 eager 参考模型和候选模型。每次使用独立缓存。首次调用含编译和方案选择，另预热 15 次，再以 25 次前向为一组，首尾同步，共 31 组。稳态数字是每组平均每批用时的中位数，排除分词和主机与设备之间的输入输出传输。

| 顺序 | 方案 | 首次调用（秒） | 稳态（毫秒/批） | 选中的执行方案 |
|---|---|---:|---:|---|
| 1 | 新 | 20.375 | 1.9148 | fused/single |
| 2 | 旧 | 16.786 | 1.9517 | fused/single |
| 3 | 旧 | 16.946 | 2.0892 | fused/single |
| 4 | 新 | 20.450 | 2.1032 | fused/single |

每版汇总两个独立进程的中位数，旧版 2.0205 ms，新版 2.0090 ms。前后两对分别快 1.89% 和慢 0.67%，合计时间下降 0.57%，目前无法确认有稳定收益。首次调用由 16.87 s 增到 20.41 s，增加 21.03%。

**数值回归**　4 次的 FX 输入图、eager 输出和候选输出各自的 SHA-256 均一致。每次的 10 × 384 个 FP32 输出全部有限，最大绝对误差 4.47 × 10⁻⁸。在逐项 `abs(actual - ref) > 0.0003 + 0.0003 * abs(ref)` 的判据下超差 0 项。本次只完成固定输入的输出回归和推理计时，未跑 FP16、正式 A100 任务得分或 749 模型队列。

**候选变化**　旧版有两个回放阻断点，只编译一份。新版保留了 13 个 LayerNorm 融合，FX 候选由 43 降至 42，1 个普通逐点节点留给 Inductor。选中的方案里 Scheduler 对 2 对候选打分，其中 1 对有私有读边。原生主评分仍然优先，不能据此推断同分规则改变了这张图的执行顺序。

新版编译了 5 份图。行流水线没有合法窗口，另外 4 个逻辑方案按执行代码去重后剩 2 个，均通过输出检查。两轮都选中融合方案，另一个物化方案在内部计时中较慢。胜出方案的 Scheduler 节点数均从 80 降至 78。旧版和新版的编译器累计生成内核计数分别为 29 和 132，包含未入选方案，不能当作每次推理的发射次数。后续应优先在编译前识别无可用窗口和同一执行代码，降低搜索开销。

## 补充验证与回执

- 目标 P800 的调度、索引、存储等测试 67 项通过。CPU 上 Torch 2.9.1 的相关回归 108 项通过，跳过 6 项依赖设备的用例，这些用例在 P800 上均已覆盖。
- 本机 RTX 4070 Laptop 上 Torch 2.16 开发版的调度和索引测试 12 项通过。另有 4 项标量折叠断言在本机新旧版均失败，在目标 P800 上通过。CUDA 对照只启用可移植的 FX 和 Scheduler 路径，未调用厂商内核。本机结果不可代替 P800 验收。
- [最终校验与原始文件哈希](../../review-local/f06-all-models-20261119/results/minilm-f06-scheduler-20261212/verification.json) · [P800 四轮原始回执](../../review-local/f06-all-models-20261119/results/minilm-f06-scheduler-20261212/p800-bVnmJ9zr/) · [P800 测试](../../review-local/f06-all-models-20261119/results/minilm-f06-scheduler-20261212/p800-oWqayv97/1-after.log.zst) · [本机测试](../../work/2026-12-12/f06-scheduler-candidates/final-suite.log.zst) · [实测脚本和快照清单](../../work/2026-12-12/f06-scheduler-candidates/)
- 早期两次尝试分别停在 Triton 包版本读取和厂商 Linear 捕获。修正测试入口后的[首轮对照](../../review-local/f06-all-models-20261119/results/minilm-f06-scheduler-20261212/p800-KieaFa8x/)发现两个回放阻断点，推动了最终调整。早期数据未合并到四轮统计中。

