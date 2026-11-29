# Granite、Naver 和 Jina-ColBERT 的 P800 失败归因

以下记录基于 2026-11-29 的 routes1 FP32 批次。三个模型分别停在设备计算、AOT 图捕获和发布者参考前向。原始权重、输入和编译配置见[五模型复测清单](../../work/2026-11-29/f06-749-routes1/failure-retests/five-model-retest.json)。

```mermaid
flowchart LR
    G["Granite · 已执行设备内核"] --> A["LayerNorm 最后的 γ×u+β"] --> R["后 32 列的舍入顺序不同"]
    N["Naver · 正在捕获注意力图"] --> F["FunctionalTensor 未命中厂商类型检查"] --> P["查询投影读取 data_ptr() 失败"]
    J["Jina-ColBERT · 正在计算 FP32 参考值"] --> C["发布者选择 FlashSelfAttention"] --> D["QKV 的 FP32 dtype 触发断言"]
```

## Granite 的差异落在仿射变换

[原 Issue](F06-P800当前批次失败模型定位-20261129.md) 记录了 COO 校验修复后的首个精度问题。公开输出 `[27,10278]` 在编译路径为 0.2383562922，FP32 参考值为 0.2390221655。两条路径都选中短批次第 10 行的有效 token 12。在编译隐藏状态上用 FP64 重做词表投影、在 CPU 重做池化，都会保留这次偏差。诊断取的是这条短图的行号 942（从 0 起算）。[投影与池化对照](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-trace/root-cause.jsonl)

短图将 `32 × 93` 个 token 展成 2,976 行，隐藏维 384，`eps=1e-12`。6 个编码层各调用两次同一 `triton_tem__3`，每次读取两个 FP32 残差输入，启用仿射，只返回归一化结果。运行时读出的 xpubin SHA-256 为 `494cb0b7daeb5f967a7ed9e312917be03840a1945f12b1101fb5712a8bab24d3`，与原失败短图一致。将编译器输出的汇编重新组装后，172 字节入口和 19,728 字节 `kl3_model_layernorm` 的代码段均与原 ELF 逐字节相符。[生成的调用包装器](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/csed2erdezcfbx2r6rva6xxpgumbfcmk3jxjguv6ou4kra73adui.py) · [指令偏移与原始字节](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/granite-linked-instructions.json)

令 `u=(a+b−mean)×rstd`，列号自 0 起算。下表给出宽度 384 的实测路径。偏移分别相对于融合函数代码段和厂商发射的机器码，单位为字节。

| 实现 | 每 64 列中的第 0–31 列 | 每 64 列中的第 32–63 列 |
|---|---|---|
| routes1 融合实现 | `vmac.f.mz.rn`，对 `u×γ+β` 舍入一次 | 同一对 16 路 `vmac` 随 32 列循环重复。指令可见于 `0x4c58`、`0x4c5c`。 |
| P800 厂商 FP32 实现 | `vmac`，如 `0x10d0`、`0x10dc` | `vmul`（`0x10d8`、`0x10e4`）先舍入乘积，`vadd`（`0x10e8`、`0x10f0`）再加 β 并舍入。 |

厂商核为 `layer_norm_fwd<float,float>`。从同模型原生对照的实际发射目录取出的 11,920 字节代码与反汇编归档的 SHA-256 完全相同。[原生发射与代码字节](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/granite-native-affine-instructions.json)

每次调用分别取目标行和该次误差最大的行，共 24 行、9,216 个 FP32 值。两条路径的残差和一致，重放融合统计所得的 24 个均值、24 个逆标准差分别与原生算子导出的统计量逐位相等。全列使用单次舍入重现融合输出 9,216/9,216。按上表交替使用两种舍入重现原生输出 9,216/9,216。两组结果有 557 个值位型不同。12 次调用各自与同输入原生算子的最大绝对差均不超过 4.77×10⁻⁷，每次单独比较都在原容差内。[逐位重放及原生统计](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/granite-row-replay.json) · [重放程序](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/replay_rows.py)

仅将第 1 次融合调用换为同输入的原生残差加 LayerNorm，原失败坐标的有符号误差从 −6.65873×10⁻⁴ 变为 +6.82771×10⁻⁵，整个子图仍有 1 项超差。逐个替换其余 11 次调用也都未使整个子图通过。12 次一起替换，子图超差归零，最大绝对差 1.19×10⁻⁷。微小的仿射舍入差异沿编码层与词表投影传播，最终跨过了公开输出门槛。[逐调用实机对照](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-isa-layers/root-cause.jsonl)

保留融合内核，独立诊断 wheel 仅修改 FP32、宽度 384、带仿射且单输出的残差 LayerNorm。它令每 64 列中的后 32 列分别执行乘、加。新短图的机器码中，宽度分支命中 384 后，偏移 `0x5180`的 `vmul` 结果由 `0x5184` 的 `vadd` 使用。两次运行的权重清单、64 条输入摘要、FP32 和编译设置一致。完整模型 3,216,960 项全部通过，最大绝对误差从 6.65873×10⁻⁴ 降至 1.19209×10⁻⁷，超差 1 → 0。该结果对应独立诊断包 `7110c9c5…`。[整模型结果](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-isa-affine-control/status.json) · [包内差异与配置核验](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/affine-control/comparison.json) · [修正后的指令字节](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/affine-control/short-graph/linked-instructions.json)

## Naver 的厂商 Linear 漏判 AOT 的外层张量

修复两种索引写入和视觉末层归一化的输出步幅后，原批次的 16 张图和 16 条文本进入 ModernVBERT 的 SigLIP 视觉池化头。FX 节点是 `multi_head_attention_forward(query,key,key,768,12,...)`，使用学习到的单个查询，K/V 共用同一张量。FX 图把查询沿批维复制 224 次。AOT 分析前向元数据及输入突变时，`_in_projection_packed` 首先调用查询投影 `linear(q,w_q,b_q)`，经 `torch_xmlir.nn.linear` 进入 Hydrax 的 `_should_fallback`。[原始 FX 图、失败栈与配置](../../work/2026-11-29/f06-749-routes1/failure-retests/naver-norm-canonical/status.json)

厂商代码先检查 `isinstance(t, FakeTensor)`，后面使用 `t.is_cuda and t.data_ptr() != 0` 选择执行路径。在原运行的 Torch 2.9.0+cu129 及 Hydrax 环境做了只改变外层类型的对照。普通 FakeTensor 命中前置检查。AOT 的 FunctionalTensor 包住完全相同的 FakeTensor 后，三项 `isinstance` 均为假，查询投影在厂商 `_linear.py:45` 复现与整模型相同的异常。相同的 FunctionalTensor 经过历史 M01 的显式 Linear 边界，能产生形状 `[1,224,768]`、dtype FP32 的查询输出元数据。该对照使用同版本厂商环境的元数据执行。[厂商检查源码与两种张量的对照](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/naver-fake-projection.json) · [最小复现](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/naver_functional_probe.py)

M01 已有与 768 维、12 头视觉池化交叉注意力匹配的改写，原批次的运行器按模型/修订决定安装范围，Naver 没有进入该分支。该次运行缓存中有 6 份设备 ELF。已生成的包装器可见早先的两种索引写入。失败栈位于 AOT 解释查询投影的阶段，该节点尚未生成可发射的设备代码。[M01 历史记录](../FlagTree问题修复索引.md#M01) · [原版安装条件](../../review-local/f06-all-models-20261119/results/7f5be735d0dba35803cf-float32-1795950221223810645/model_probe.py) · [当次编译缓存](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/naver-norm-canonical-cache.json)

随后在 P800 上使用同权重、同输入、同 FP32 配置，只增补 M01 视觉池化投影。运行记录显示恰好改写 1 处注意力，候选前向完成并进入公开稀疏输出比较，证实指针异常已经消失。新的失败是 COO 结构检查，其共用异常同时覆盖布局、dtype、形状、合并状态和索引，本次记录未区分具体字段。[M01 整模型对照与新失败栈](../../work/2026-11-29/f06-749-routes1/failure-retests/naver-vision-secondary/status.json)

## Jina-ColBERT 的注意力选择漏掉了运行 dtype

[M46 的加载修复](../FlagTree问题修复索引.md#M46)覆盖发布者权重校验。原修订配置声明 `torch_dtype=bfloat16`、`use_flash_attn=true`。M46 的显式提升已将 295 个权重张量核验为 FP32。当次状态虽记录 Hugging Face 的 `attention_implementation=eager`，发布者在构造 mixer 时另行调用 `get_use_flash_attn`。它只查私有配置、`torch.cuda.is_available()` 和 `flash_attn` 包是否可发现。在 P800 的 CUDA 兼容接口上，实际选择了 `FlashSelfAttention`。[原配置](../../review-local/f06-all-models-20261119/models/jinaai__jina-colbert-v2/config.json) · [发布者分支选择](../../review-local/f06-all-models-20261119/dependency-models/code-92b051f3adfc01caf083/modeling_xlm_roberta.py) · [实际加载状态](../../work/2026-11-29/f06-749-routes1/failure-retests/jina-colbert/status.json)

QKV 由 FP32 投影产生，传入 `FlashSelfAttention.forward` 即在 `mha.py:102` 命中 dtype 断言，该处仅接受 FP16/BF16。该断言在定长、变长两个 FlashAttention 函数调用之前。本地引用的 `modeling_xlm_roberta.py`、`block.py`、`mha.py` 已逐份与实机缓存修订 `bd55a5ec…` 核对哈希。失败运行处于 `fp32_reference`，F06 审计 0 条，独立缓存 0 份 ELF、0 份 xpubin。[实机调用栈](../../work/2026-11-29/f06-749-routes1/failure-retests/jina-colbert/run.log) · [源码哈希与独立缓存](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/jina-colbert-cache.json)

仅关闭私有开关，确认全部 24 层切换到发布者的 `SelfAttention`。对照编译包装器包含 48 处批量矩阵乘调用及 softmax 的源节点映射，运行日志也记录了厂商 batched GEMM 发射。同修订、同 64 条文本，完整 FP32 输出 `[64,196,128]` 共 1,605,632 项全部通过，最大绝对差 2.92435×10⁻⁵。由此可以将 FP32 路径的兼容问题定位在发布者构造 mixer 的决策处，调整该处的 dtype 选择即可保留已经验证的普通注意力路径。[普通注意力的生成代码记录](../../work/2026-11-29/f06-749-routes1/failure-retests/granite-naver-colbert-isa/colbert-native-attention-cache.json) · [完整 P800 对照](../../work/2026-11-29/f06-749-routes1/failure-retests/colbert-native-attention/status.json)
