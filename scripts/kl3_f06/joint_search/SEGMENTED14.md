# 12 月 14 日的分段捕获与候选生成

新任务用 `build_joint.build()` 或命令行组装。旧控制器传入 v26 父目录的调用仍由 `build_reunion(parent)` 处理。两种运行包的候选记录和性能数据分开保存。

```mermaid
flowchart LR
 A[原适配器 forward] --> B[Dynamo 允许分图]
 B --> C[同一静态形状共享捕获]
 C --> D[各段提出布局和精度候选]
 D --> E[检查回放条件并生成调度]
 E --> F[完整输出检查和端到端计时]
 F --> G[获选入口跑完整任务]
 G --> H[双塔入口沿用获选策略]
```

从项目根读取 `work/2026-12-14/f06-retest-749` 的 10 个原始文件与 `0.3.90+v51e.retest20261214.n16n14`，验证原始摘要。模型入口选择 `inductor`、`fullgraph=False`、`dynamic=False`。保留原始适配器兼容代码、共享捕获、候选发现、精度恢复、调度筛选和完整输出验证。输入长度变化仍由原有守卫处理。不会强制某个图、模型、获胜路径或发射数。

`assess.py` 在任务独立目录校验解包的 wheel，优先加载它，要求冷缓存并核对 FlagTree build13 的库和编译后端。外层运输环境仍单独验证。原始模型脚本只跳过输出验收结束后的旧 `f06_phase` 机器码转储。新计时器在预热后对两个完整输入流按相反顺序测量，统计同步前向总时间。最后单独记录发射数。任务得分使用同批 A100 的绝对相对差严格小于 5% 的要求，公开输出验证单列。ViDoRe 原生评测绕过适配器时，缺批将终止该次计时。

## 运行文件

从 FlagTree 项目根设置 `Q` 为统一工作树的 `scripts/kl3_f06/joint_search`，`DEST` 为新目录。外层按项目日志规范调用。

```sh
PYTHONPATH=. python3 -B "$Q/build_joint.py" "$DEST"
PYTHONPATH=. python3 -B "$Q/build_joint.py" --verify "$DEST"
```

新队列在封存任务输入前用 `segmented14_release.task_fields(parent_fields, DEST)` 构造输入。它返回与原输入工厂相同签名的函数，保留模型、输入修订、机器与设备检查，并重新计算新任务文件摘要。该版本的任务清单在 `build13/whole749/restore14/inputs.json`，对应的 `inputs14.deploy(key, host)` 复查每个新任务的摘要。现有队列仍使用自己的签名和验收代码。

## 验证范围

`check_segmented14.py` 在独立进程校验包、静态形状再用、分图、双塔绑定、错误拒绝和模拟计时。历史图回放另读 `all-path-audits.json`、`status.json` 及 FX 文本。回放使用已有的物理行调度信息和计时，不能推导新的设备速度、任务精度或实际发射覆盖。真实任务以新包的 `runtime.json`、`selection14.json`、`task-audits.json`、各轮输入摘要、`execution.json` 和租约内的前后健康检查为准。
