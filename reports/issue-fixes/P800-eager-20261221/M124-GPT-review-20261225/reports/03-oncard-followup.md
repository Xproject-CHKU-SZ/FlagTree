# M124 · Jina FP32 整模实卡复核

2026-12-25　物理 P800 1 号卡　PCI `0000:16:00.0`　修订 `aca45de6945b5dc6399abcd2a9c55ded5dc9111f`

**结论**　当前 P800 栈中，未适配的官方入口有明确编译失败记录。用官方未改文件加两项兼容处理，之前成功过一次，本次整模超时。复现了整模不能完成，未复现历史 NoC 错误签名。不能据此认定 FlagTree 本身无法运行 Jina 或 #2043 导致本次失败。

```mermaid
flowchart TD
  A["官方 4a8c1aeea · Jina FP32 整模"] --> B["旧记录 · 未加两项适配"]
  B --> C["LLVM 无法识别 xpu86"]
  A --> D["target 映射到 3，Hydrax 删除操作置空"]
  D --> E["上次完成 · 选优缓存指向标量 32 / 4 / 1"]
  D --> F["本次加观测 · 调优 144×12 softmax"]
  F --> G["9 次采样都在同步，600 秒超时"]
  G --> H["退出窗口记录 get_cluster_clock 任务超时"]
```

## 本次直接证据

1. [整模原始日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model/run.log.zst) 的 9 次周期栈采样都经过 [Inductor 封装第 192 行](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/torchinductor_cache_dir/ek/cek6mojvnuegrdb6hc3wz5n24lttwyq7b63t5qicwclxax77z2pm.py#L192)，随后是 `autotune_to_one_config → benchmark_all_configs → benchmark_gpu → torch.cuda.synchronize()`。[实际运行库第 291 行](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/monitor-snapshot-1798212032.json) 位于一批计时事件之后，等待的工作可能包括事件、缓冲区和待测内核。栈本身无法指向具体指令。
2. [退出回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/exit.json) 为 124，启动到退出约 606.56 秒，含 600 秒预算及结束进程的时间。[最后状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model/status.json.zst) 仍为 `running`，整模没有返回可比输出。进程被终止前没有保存内存中的提交序列，不能把空列表解读成没有发射。
3. [本次驱动日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/driver-window-1798212262.json#L87) 中，同卡主机 PID 2714024 报 `KL_XID_KERNEL_EXCEPTION`。错误任务为 `_Z17get_cluster_clockPVy`，168 字节，cluster 9 和 11 报 `reason[29] task timeout`。事件在退出窗口才出现。journal 与 dmesg 各 67 条，是同源记录，两种时间戳有偏移，不能判定异常相对终止信号的先后或首因。[默认汇总](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/model-result.json) 的 `device_error=false` 只检查进程日志，漏掉了驱动异常。
4. [历史驱动窗口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/device-window-1798104317.json#L24) 有 `kl3_wait_for_noc_idle() timeout`、原因 4 和 23。本次两份内核日志都没有这些标记，应用日志也没有 721 或 700。另一次 [旧超时](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798201233548221376/model/run.log.zst) 的栈指向 12×384 的 `triton_red__0`，不能与本次合并归因。
5. [最终缓存核验](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-cache/verified.json) 和上次成功运行的全部四个注意力候选逐一匹配内核源码、xpubin 和 ELF 代码段。本次未产生该注意力内核的 `.best_config`。唯一的一份选优文件属于更早的其他内核。不能指定本次超时的是向量或标量候选。

[跨运行核验结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/full-model-verification.json) · [核验脚本](verify_run.py)

## 怎样判断“官方能否跑通”

| 条件 | 实测结果 | 可核对的原始材料 |
|---|---|---|
| 旧试验，官方构建，没有两项测试侧替换 | LLVM 19 报无法识别 `xpu86-baidu-none-gnu`。在这套软件组合上，未适配的整模入口失败。 | [测试入口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/official_main_probe.py#L1356) · [失败日志](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/model/run.log.zst) |
| 旧试验，目标映射后仍调用 Hydrax 原逻辑 | Dynamo 追踪在 `_tensor_state` 处报 AttributeError。该包装还尝试了异常捕获。 | [入口](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202129782690401/official_main_probe.py#L1376) · [状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202129782690401/model/status.json.zst) |
| 旧试验，目标映射和 Hydrax `_del_state` 无条件返回 | 整模一次前向返回且同步成功，1 个 FP32 输出相对同输入 P800 eager 的绝对误差为 `2.5063753e-5`。没有完整任务分数。 | [旧结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model-result.json) · [原始状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model/status.json.zst) |

本次独立运行沿用第三行的入口，在全新的运行目录执行 `torch.compile(adapter.forward, backend='inductor', dynamic=False, fullgraph=False)` 并传入原输入。它包含整模前向，可分图编译。没有强制某个 XBLOCK，没有关闭向量化。相较上次通过的入口，增加了[进程内观测代码](observe.py)，跟踪 TTXIR、二进制、发射和选优返回，可能干扰计时。两项兼容处理仍然存在。因此不能把本次运行称为零适配原生路径，也不能排除观测代码改变运行行为。

[本次启动回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/launch.json) · [入口及观测位置](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/official_main_probe.py#L1357) · [文件校验](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/assets.json) · [进程映射](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/loaded.json) · [上卡前自检](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/native-before.json)

## 从整模缓存恢复注意力内核

在上次运行和本次运行中，先匹配调用实参 `buf3, arg3_1, arg4_1, 144, 12`，再用内核源码、汇编 `.file` 与 `.loc 1 55` 对应到最后一行 `tl.store`。同时验证 ELF 的 `.text.triton_per__0` 在同目录 xpubin 中只出现一次。排除了同名的 12×384 LayerNorm。这里的标量或向量指结果进入本地缓冲区时的指令，随后均有 `s_lm2gm` 搬运到全局内存。

| 缓存键前缀 | warps | xpubin SHA-256 前缀 | 写回局部缓冲的指令 |
|---|---:|---|---|
| 4AFZVTKK | 8 | b88e3bd64ccd | `vstore_mask16.mz` × 2 |
| BJPD7RR7 | 2 | 06309c4521e6 | `storeli.w` |
| IILTHE46 | 4 | c6d321184ced | 循环中两条 `storeli.w` |
| UGA3PBUP | 2 | 2b65da36daad | 两条 `storeli.w` |

[上次选优记录](model-cache/torchinductor_cache_dir/ys/927695a544d171a297a457723adf57f0b5f22720d5ef32a271d084e6a278931e.best_config) 的 `triton_cache_hash` 指向 `IILTHE46…`，即 32 / 4 / 1。其 [ASM 第 691–749 行](model-cache/triton_cache_dir/IILTHE46ORRLGPYK5EOGWNMDMJK5LRRNXS3L4VDVTZVU5BOVA6DA/triton_per__0.asm#L691) 使用相对偏移 0、4，再按 8 字节递增，循环上界 32。结果写入 0 至 28 字节处的 8 个 FP32 位置，没有历史 5092 字节程序中的 +128 / +192 写回模式。仅此局部循环无法证明整段访存安全。上次缓存提供强选优证据，缺逐次发射记录。

[上次二进制核验](prior-cache-check.json) · [本次运行中的快照](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/attention-in-progress/verified.json) · [核验逻辑](audit_card.py)

不同结果之间没有数值上的直接矛盾。此前直接 JIT 的 757/1728 是融合整型掩码、XBLOCK 128 的历史算子对照 CPU FP64。本次整模使用预先处理的 FP32 加性掩码。上次整模最终输出只核对一个数，不能代替逐元素 softmax 比较。

## 运行完整性和安全收尾

- 第一次启动协调器和第一次复查短时查询均在模型发射前结束。实际只发射一个新整模运行。运行中本地协调进程收到终止信号，项目租约有中断，[恢复进程](p800-03/reservation-1/lease.json) 只接收原运行的回执。远端原有监督持续运行，[占用回执](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/host-occupancy-receipt.json) 覆盖 148 个采样，1 号卡未观察到外来计算进程。抽样不能保证连续排他。
- 只对 1 号卡发出[交接请求](p800-01/transfer.json)。6 号卡原控制器随后在[待命复查](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/pr32-f06-749-20261224-build13-reunion/fleet/slot-1-6-1798208424631801885/idle-1798211689283910735.json) 发现本次进程的设备句柄，自行[释放](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/pr32-f06-749-20261224-build13-reunion/fleet/slot-1-6-1798208424631801885/release.json)。该次 6 号卡显存和利用率均为零，不能据句柄推断在此卡有计算。
- 1 号卡发生超时后[保留现场](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/hold.json)并[释放租约](p800-03/reservation-1/release.json)。未发射事后原生自检，不能称卡健康或掉卡。[只读复查](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798211592401718925/closure-1798212255006755072.json) 时两卡都没有计算句柄和项目锁。本次没有执行设备复位或新一轮上卡。
- 最小后续实验应在调度和健康状态恢复后，用相同原输入和整模入口重跑，在每个候选计时前和同步返回后立即持久化候选哈希、配置及阶段，在正式调用后另记胜者。保留一轮去掉观测的原入口对照。若只在观测开启时超时，应先检查观测扰动。若稳定指向同一候选，再分离事件计时和内核执行。出现设备故障则停止，单次超时不能直接归因于标量写回。
