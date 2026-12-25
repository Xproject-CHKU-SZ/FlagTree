# M124 · 官方 FlagTree 上的 Jina 整模实卡复测

2026-12-25　`jinaai/jina-reranker-v1-tiny-en`　P800 KL3　FP32　TorchInductor 整模

**使用官方未打补丁的 FlagTree `4a8c1aeea` 跑完整模，未复现掉卡；模型数值和前后原生自检都通过。** 测试过程只在 Python 测试脚本中做了两项运行时兼容处理，未改动官方 FlagTree 文件：把 Torch CUDA 兼容层上报的 SM86 目标映射到实际 XPU arch=3（等价于项目已有的 U12 兼容处理），以及让 Hydrax 状态清理在 Dynamo/FakeTensor 下跳过（官方 Torch 2.9 在删除 FakeTensor 属性时报 `AttributeError`）。

## 运行与结果

| 项 | 值 |
|---|---|
| 官方 FlagTree | `flagos-ai/FlagTree` `4a8c1aeea679dd9e20bd4968ec5ed0d0313682a2`，`libtriton.so` SHA-256 `25603efb…`，无补丁 |
| PyTorch 记录 | 官方 `torch-v2.9.0-record`，Triton 3.6.0 |
| 主机/卡 | 1 号机 43.179.154.78，物理卡 1，PCI `0000:16:00.0` |
| 运行标签 | `4d878f30dd28723fd736-float32-1798202628486270822` |
| 结果 | `state=passed`，`rc=0`，`noc=false`，`device_error=false` |
| 内核 | 整模实际编译 18 个 Triton 内核，含注意力 softmax（`triton_per__0`：`aten.view/div/add/prepare_softmax_online/sub/exp/aten._softmax`） |
| 数值 | 与 P800 eager FP32 参考比较：最大绝对误差 `2.5064e-05`，超差元素 0，容差 `atol=rtol=0.0003` |
| 健康检查 | 执行前后同卡原生自检均通过，占用门禁通过 |

完整回执：
- [模型状态](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model/status.json)
- [模型结果](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/model-result.json)
- [测试记录](/home/f/Documents/FlagTree/review-local/f06-all-models-20261119/results/4d878f30dd28723fd736-float32-1798202628486270822/experiment.json)
- [测试脚本](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/official-fullmodel-noop/fullmodel_worker.py)

## 之前单算子实卡结果

在卡 7 上单独运行官方 FlagTree 从原始 Jina Triton 算子生成的标量写回内核（`xpubin` `0af121e7…`，离线检查 16/32 写回越界）时，内核首次提交即触发设备异常：进程同步时报 `cudaErrorIllegalAddress` / `status=700`，驱动日志记录 `load/store operation exceed memory size` 和 `KL_XID_KERNEL_EXCEPTION`；但同卡原生自检随后通过，没有出现历史那种 NoC 超时或持久掉卡。其结果目录：[标量内核实跑](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/scalar-jit/m124-jit-scalar-4a8c1aeea-float32-1798199556755824218) · [同卡后检](/home/f/Documents/FlagTree/work/2026-12-21/p800-eager-image/server-replay/repair11/exact367-score/retest-local154-deployed/review/m124-single-card-20261224/official-jina-20261225/upstream-4a8c1aeea-20261225/scalar-jit/postcheck-1798199622567406154/native-after.json)。

## 边界说明

- 官方 FlagTree 从 Jina 原始 Triton 源码默认生成的是向量写回（离线检查 0/32 越界），官方整模也走这个默认路径，因此没有触发历史故障中的标量写回越界。
- 历史故障归档的 5092 字节标量内核（`f4be60d1…`）可以由官方后端从历史 LLVM IR 逐字节重放，但它不是当前官方 FlagTree 面向原始 Triton 源码的默认编译产物；本次没有把它作为“官方默认整模”结果计入。
- 之前一次把 Torch 设备能力直接改成 3 的变体曾让 Inductor 调优的 layernorm `triton_red__0` 在同步处任务超时（驱动记录 `task timeout`、`XPUERR_KEXCEPTION`）；该变体改变了 Inductor 配置，不能作为官方 FlagTree 整模掉卡证据。
