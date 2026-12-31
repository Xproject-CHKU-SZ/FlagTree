# F06 在 Inductor IR 上选择融合方案

这是 build13 无历史提名运行包的独立改造。原始包和原生成入口保持不变。启用后每个张量入口直接进入 F06 的原生 Inductor 后端，跳过 Joint 的 FX 掩码搜索、row_direct、预先折叠的 row_inductor 和分桶竞赛。保留实际输入预检、厂商对照、完整任务双序确认、独立回放及公开输出核对。

```mermaid
flowchart TD
    A[Dynamo 捕获 FX] --> B[原生 Inductor lowering]
    B --> C[Scheduler 枚举合法候选并筛选后端优先级]
    C --> D[F06 估算算术工作量、访问字节和输入存活期]
    D --> E[选择同一轮内不重叠的融合对]
    E --> F[原生合法性复查、环检查和后端融合]
    F -->|还有下一轮| C
    F --> G[原生调度和内存复用]
    G --> H[Triton 内核交给 FlagTree 编译]
    G --> I[保留厂商库调用]
```

## 接入

在与 tier_release 相同的 Python 导入环境中，向 `ir_release.build(files)` 传入原始 build13 frontier cold 的完整 Python 文件名到文本的映射。为每个实验臂单独构建和签名，按返回值更新任务的 files 和文件散列。两个新臂使用相同文件，环境选项分别进入任务签名。原始 99 个 Python 文件中只改变 `reunion.py`、`schedule_competition.py` 的副本文本，增加 `f06_ir_plan.py`、`f06_ir_scheduler.py` 和 `f06_ir_route.py`。补丁锚点不唯一、重复应用或叠加旧三级包会失败。

|环境|执行路径|用途|
|---|---|---|
|未设置或 F06_INDUCTOR_IR=0|原有搜索|旧包对照建议直接使用原签名|
|F06_INDUCTOR_IR=native|symbolic/f06_ir_native|只观测同一原生编译器的候选和最终节点|
|F06_INDUCTOR_IR=1|symbolic/f06_ir|启用解析式评分和选择|

两个 IR 模式均关闭独立的 `F06_THREE_STAGE`。旧路径与新路径的冷启动差异包括取消 FX 试跑的影响。单独衡量调度选择器时应比较 native 与 1。同一进程不得切换模式复用已编译函数。

- 使用 `FLAGTREE_P800_ROW_COSTS` 中的 launch_us、copy_bytes_per_us、matrix_flops_per_us 初值。标量操作数用循环范围与操作数估算，矩阵吞吐作为初始代理值，未对逐点和归约分别标定。每个内核估时为发射开销加上计算耗时与访存耗时的较大值。用两次独立执行的估时减去融合后的估时和延长输入生命周期的代价。不同索引读不重复扣除，保留公开和多读者结果的写回。可设 `F06_IR_MIN_GAIN_US`，默认零，估计收益不超过该值的已评分配对不进入本轮。
- 每轮使用原生枚举一次的当前候选。冲突连通分量最多 14 个节点时精确求最大权不相交匹配。更大分量比较原生顺序、按收益和按冲突度构造的三种匹配。下一轮对实际融合后的节点重新估价。最优性只针对小分量单轮的估计目标。没有枚举所有跨轮分区。
- 未知开销、模板、别名、写入和间接索引所在的连通分量沿用原生候选。普通外部调用保持后端约束。这个版本未拆开 SDK 内部计算，也没有添加新的 QKV 打包模板。分块的 SRAM、寄存器与有效性检查留在具体后端。张量总字节不能用作片上资源超限的证明。
- 作用域仅覆盖一次 lowering，保存已有 pre/post 钩子和调度器实例方法，退出时恢复。禁用该编译范围的 FX 和 AOT 图缓存。编译成功必须有调度器回执，已编译函数仍可重复执行。无法覆盖的输入组保留厂商对照，硬件异常继续交原流程处理。

## 回执与判定

核对 execution.json 的 search_origin 为 cold-inductor-ir，ir.route、ir.release、ir.rates 对应签名。单独比较 ir_prepare_s 和 prepare_s。先读 inductor-ir.json 的 groups、graphs、rounds 和回退记录，再查 screening.json、length-result.json、coverage.json。ir_qualified_groups 代表通过预检的组，ir_selected_calls 代表最终实际采用的批次。全部回退时不计作 IR 获胜。统计轮内候选次数会包含跨轮重复，proposed 也可能被原生检查再次拒绝。最终节点数和生成内核数分别核对。

P800 复测保持同卡、同批、相同输入和独立缓存。完整 FP32 与 FP16 评测均以同批 A100 关闭 FlagGems 的任务主指标为基准，相对差绝对值严格小于 5%。逐项数值按同输入 P800 eager FP32 另验，FP16 最终写回前值及其回写按原契约复核。编译时间、选路、稳定推理和精度分列。

## 离线复验

在项目根使用日志归档器执行 `check_ir.py <原始 payload 目录>`，把根目录和 PyTorch 2.9 依赖目录加入 PYTHONPATH。检查源码哈希、穷举对照、阈值、动态形状、别名、异常退出和运行包中的调度入口。CPU 集成测试替代设备会话与输入适配，实际调用 torch.compile 和 Inductor。

本机性能复核用 `measure_ir.py native|planned <全新回执.json> --device cuda --dtype float32|float16`。添加 work/2026-11-23/local-validation/scripts 到 PYTHONPATH，使用同目录 env-python、离线模型和每进程独立的 TORCHINDUCTOR_CACHE_DIR 与 TRITON_CACHE_DIR。固定输入，独立加载同一检查点的 FP32 参考。冷启动从 torch.compile 开始计到首次前向完成同步，稳态预热 15 次后计 31 组，每组 25 次前向。该测试只验证主机端选择器和本机编译结果。
