# M124 · Jina 在官方纯净 FlagTree 上的分阶段复现

2026-12-25　`jinaai/jina-reranker-v1-tiny-en`　P800 KL3　FP32　注意力 softmax

**纯净版可以重新生成错误的标量写回。使用历史 LLVM IR 还可以逐字节重建故障内核。现有资料无法将历史掉卡归因到某一条写回指令。** 本次只做离线编译与验证，未发射设备任务，637 项队列保持停止。

## 从不同位置开始重编

```text
历史 TTIR（前端中间代码）
   ├─ 默认选型 → 向量写回 → 通过本次写回位置检查 → 与纯净版实卡程序相同
   └─ 仅关闭向量化 → 标量写回 → 复现写回越界

历史 TTXIR（已确定设备布局）
   └─ 重新经过 LoadStoreOpToLLVM.cpp → 复现写回越界 → 指令段与现场不同

历史 LLVM IR（已经完成上述转换）
   └─ 只重新生成机器码 → 指令段与现场相同 → 无法单凭此步判定上游根因
```

| 编译起点 | 是否重新执行相关转换 | 越出目标范围的写回位置 | 指令段长度 | 与故障指令段一致 |
|---|---|---:|---:|---|
| [历史 TTIR，默认选型](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-ttir/stage.json>) | 是 | 0 / 32 | 2,740 字节 | 否 |
| [历史 TTIR，仅关闭向量化](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-scalar-regression/stage.json>) | 是 | 16 / 32 | 2,020 字节 | 否 |
| [历史 TTXIR，保留原布局](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-ttxir/stage.json>) | 是 | 16 / 32 | 5,852 字节 | 否 |
| [历史 LLVM IR](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/repeat-dec-llir/stage.json>) | 否 | 16 / 32，输入中已有 | 5,092 字节 | 是 |

[11 月 29 日任务](</home/f/Documents/FlagTree/work/2026-11-29/f06-749-routes1/failure-retests/fault-jina/driver-match.json>)和[12 月 24 日任务](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/experiment.json>)的归档分别重编，四种条件的结果逐组一致。静态检查逐项核算 128 字节局部输出区的 32 个 FP32 写回位置。三组标量路径的位置序列一致。该统计只覆盖最后的写回，不能用来判断是否读错行、设备是否实际执行了全部写回或整模精度是否达标。

**编译器归属。** [官方源校验](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/git-proof.json>)和[构建记录](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/verified-build.json>)对应 `flagos-ai/FlagTree` 提交 `4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2`，构建无自有补丁。归档中间代码来自历史任务。纯净版编译器使用原有转换流程，没有应用 #2044。重新编译历史 TTXIR 和切换标量写回得到的结果均支持 [#2043](https://github.com/flagos-ai/FlagTree/issues/2043) 的标量写回问题。未独立验证行距问题是否参与此次故障。

## 实卡记录和证据边界

- **历史故障。** 12 月 24 日记录有 NoC 超时，[同卡原生后检](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/native-after.json>)未通过。由该次归档 LLVM IR 重建的汇编文件、ELF、内核指令段和设备程序均逐字节相同。[驱动快照核查](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798104225719888009/vendor-code/kl-kernel-5.0.21.47/verification.json>)确认内核身份，无法确定异常 PC，不能确认最后执行或最先出错的指令。
- **纯净版直接 JIT。** [已完成的实卡运行](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/model-result.json>)只发射一次，成功同步并读回，[退出后自检](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/native-after.json>)通过。当次没有 NoC 超时。[算子数值核对](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/reference-crosscheck.json>)对照相同输入的 CPU FP64，有 757 / 1,728 个值超差。该数字是单算子误差计数。默认 TTIR 重编、原编译网格重编和直接 JIT 配置重编的设备程序均与这次实卡记录一致。
- **纯净版整模。** [原生 Inductor 整模记录](</home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798172192364233896/model-result.json>)在 LLVM 目标选择阶段失败，未完成可比的故障内核执行。该记录不能证明纯净版整模不会掉卡。

## 可复核材料

[全部对照与 SHA-256](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verified-results.json>) · [分阶段离线编译脚本](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verify_stages.py>) · [独立校验脚本](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/offline-2044/jina-m124-replay/verify_results.py>) · [原始内核身份对照](</home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/direct-jit/m124-jit-4a8c1aeea-float32-1798173677565535147/kernel-identity.json>)

直接从 TTXIR 调用通用封装时缺少早期阶段写入的运行元数据。表中 TTXIR 行使用官方分阶段接口，先由同一份 TTIR 初始化编译选项，再输入归档 TTXIR。校验涵盖生成的目标文件及设备程序，未将封装报错算作成功运行。校验脚本只读取已有产物。
