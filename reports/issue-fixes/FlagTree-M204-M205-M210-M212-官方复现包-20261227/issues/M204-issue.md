# [XPU] 跨行掩码写回在尾部空段发出零长度 DMA

**问题定位**　【设备异常】带行距的跨行 LM2GM 写回在末尾有效元素不足时，会把首段或末段长度算成 0，仍向设备发出零长度 DMA。`LoadStoreOpToLLVM.cpp · lowerLocallyContinuousSmallRow` 只在部分分支检查传输长度，没有按剩余有效数逐段截短。

**问题后果**　P800 上宽度 77、物理行距 80、FP32、32 行、BLOCK=32768、6 个程序的掩码填充写回返回 CUDA 719；驱动日志在 `cluster[9]` 报 `reason[7] dma operation length equal zero`。原整模故障位于 CLIP、EmbeddingGemma 等的填充写回。

**如何修复**　对 LM2GM 的首段、整行段和末段分别把有效长度限制在 `[0, bufLen]`，每段只有剩余有效数大于 0 时才生成 DMA，并把传输长度截短到该段实际有效数。空段直接绕过描述符构造，其他搬运方向保持原路径。

**修复的依赖关系**　无。建议补丁见交付包 `patches/M204.patch`。

**复现包**　`M204-repro.zip`。包含 `test_kl3_padded_tail.py`、官方与修复 AOT 镜像 `kernel.xpubin`、元数据、`one.py` 以及 P800 原始回执。源码复现可在匹配的 P800 环境运行 `pytest -q test_kl3_padded_tail.py`；先应用补丁并重建可对照修复结果。

**本地测试环境与结果**　官方纯净库 `4cb78fda4`（tree `15953dadee`），`libtriton.so` SHA-256 `25603efb9550…`。P800 官方镜像返回 719，驱动明确记录 `reason[7] dma operation length equal zero`；随后独立原生健康检查通过。叠加候选补丁后同一输入 `rc=0`、`bad=0`、`max_abs=0`，32×77×80 输出逐元素相等，前后各 128 元素的保护区和输入均未改写。原始回执见 `evidence/M204/`。
