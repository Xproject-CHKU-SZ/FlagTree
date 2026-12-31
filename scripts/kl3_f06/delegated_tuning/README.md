# P800 上的 F06 与 FlagTree 协同调优

适用于 build5 的 XPU 版 Triton 3.6 和 F06 v26。运行器在独立模型进程内调用已交付的 FlagTree 自动调优器。原始 v25 全量进程使用原有代码和缓存。

~~~mermaid
flowchart TD
    A[F06 保留预处理并捕获变长张量图] --> B{任务类型}
    B -->|矩阵乘、线性层| C[FlagTree XPU 生成合法分块]
    B -->|多配置逐点核、归约核| D[Inductor 提供已编译候选]
    C --> E[同操作数结果与保护区检查]
    E --> F[FlagTree 比较分块与原实现]
    D --> G[FlagTree 选择具体发射配置]
    F --> H[F06 对整模候选计时与任务验收]
    G --> H
    H --> I[整模得分和纯计算发射逐批核对]
~~~

## 边界

- `ft_tiles.py` 直接调用 FlagTree XPU 的 `block_size_candidates`。针对 Linear、mm、二维 matmul、bmm 和单位倍率行偏置 addmm，按行数区间生成配置。仅支持连续左操作数、连续或末两维转置的右操作数，以及 FP32、FP16、BF16 的同类型稠密浮点输入。为保证地址正确，N 和 K 必须能整除对应分块。输入、网格和尾行掩码始终使用真实尺寸。
- `ft_runtime.py` 调用 `triton.runtime.autotuner.Autotuner`，每组最多实测三个合法分块和原实现。原实现也可获胜。不同设备、数据类型、布局、批次平面数、N、K、地址对齐、数学设置和行数区间分别选择。只缓存配置与已核对的行数。遇到区间内的新行数时，重新核对选中内核的结果和保护区。当前进程结束时清空配置，避免未经验证的跨模型共享。
- `ft_generated.py` 把 Inductor 多配置发射器的选择交给 FlagTree，保留原有流、可变实参保护、原生计时接口及缓存写回。单配置、已命中缓存和用户自定义内核保持原调度。不会重新计时已有的明确选择。
- `build_cooperative.py` 在变长运行器上装配调优。F06 继续负责整图融合、精度计划与模型策略缓存。逐尺寸 GEMM 穷举保持关闭，避免同一次矩阵运算被两层重复搜索。只在本模型的上下文内启用新入口。模型计数器扣除调优提交，原始提交数另存。
- `cooperative_queue.py` 复用原 SQLite 数据库、设备占用检查、原生自检和回执流程。按输入与版本去重。仅替换尚未领取、没有运行记录的旧动态复测，保留原任务快照。设备或自检故障依旧走原停机路径。

## 验证

从项目根目录运行。工作目录为 `work/2026-12-19/pr32-f06-749/unified/delegated-tuning/`。其中 `compile_tiles.py`、`check_interpreter.py`、`test_integration.py` 分别验证 KL3 离线编译、解释器算术和完整调度。主机验证使用 `host_check.py` 拼接 `check_cooperation.py` 和 `test_trial.inc`，以可控计时验证选择与拒绝逻辑。不能将主机时间或模拟时间当作设备速度。

复测的 `raw/flagtree-tuning.json` 保存候选、测量、入选配置与任务期计数。矩阵乘用 `ft_calls` 和 `vendor_calls` 区分实际执行路径。逐点和归约候选另见 `generated`。逐批提交、调优扣除和完整评测结果分别见 `f06-batches.json`、`execution.json` 与 `eval.json`。只有同批 x-bench A100 任务分数、完整公开输出、所有批次发射及设备释放均核对后，才进入整模验收。
