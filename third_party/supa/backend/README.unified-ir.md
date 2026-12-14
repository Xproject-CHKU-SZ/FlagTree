# SUPA 统一 IR 接入说明

后端主体来自既有厂商 SUPA 实现，本分支接入到统一源码基线。本组增量包括 Transformers 私有 API 的条件兼容、torch_br Bool ABI 的 SUPA 专用处理，以及显式调用的统一 IR 掩码与 AV BMM 兼容候选。

运行需匹配的 SUPA/Torch BR、厂商原生 FlagTree 库和驱动。仅加入这些 Python 文件不等于获得完整可构建的 SUPA 原生编译器，不能混用其他后端二进制。

## 显式候选接口

对独立载入的候选 ExportedProgram 调用 `adapt_exported_program(program, enable_masks=True, enable_av=True)`，读取规则命中报告。掩码转换只匹配 attention_mask 的已确认扩维形态，并在改图后执行 program.validate。

直接回读时可用 `with materialize_attention_av(program):` 包围一次完整调用。该上下文按图中 AV BMM 序号物化操作数，保留 QK 与不匹配形态。必须检查命中序列；该 TorchDispatch 方案的全图编译行为仍需实卡验收。不要修改唯一的通用 PT2 原件。

模型级全图编译、动态域及完整任务精度仍待验收，历史最小图成功不等于两个模型通过。`python -m pytest third_party/supa/backend/test_unified_ir_behavior.py` 在安装 Torch 后检查匹配、负例、掩码数值及 Bool ABI 条件，不要求 SUPA 设备，不代表实卡通过。
