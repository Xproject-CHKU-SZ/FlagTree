# [XPU] 掩码归约的布尔临时区与 FP32 暂存区重叠

**问题定位**　【共享内存越界】同一条带掩码归约链先做 `i1` 布尔归约，再做 FP32 的 max、sum 时，暂存区按类型宽度直接累加偏移。`ReduceOpToLLVM.cpp · getSmemBases` 将 64 个 `i1` 只计为 8 字节，还把前一个 `i1` 区当成 FP32 指针继续索引，导致后续浮点写入落进布尔区和相邻暂存区。

**问题后果**　P800 上 rows=3840、width=15、BLOCK=16、num_warps=2 的混合归约返回 CUDA 719，驱动记录 `reason[26] sm rdwr conflict`。原整模的 EmbeddingGemma-2 与 instructor-large 在同类 softmax 形态出现相同冲突。

**如何修复**　从一个共享内存基址起用统一字节游标分配各归约操作数：元素字节数取 `(bits+7)/8`，按当前类型字节宽度对齐，以 `i8` 指针加偏移，并同时计入循环缓存结果。消除以旧元素类型继续 GEP 的路径。

**修复的依赖关系**　无。建议补丁见 `patches/M205.patch`。

**复现包**　`M205-repro.zip`。包含 `test_kl3_mixed_reduction.py`、官方与修复 AOT 镜像、元数据、`one.py` 和原始回执。匹配的 P800 环境可运行 `pytest -q test_kl3_mixed_reduction.py`；应用补丁并重建后复验。

**本地测试环境与结果**　官方纯净库 `4cb78fda4`，`libtriton.so` SHA-256 `25603efb9550…`。官方 AOT 镜像在 P800 返回 719，驱动报 `reason[26] sm rdwr conflict`；退卡后重新准入的原生健康检查通过。修复镜像运行 `rc=0`、`bad=0`、`max_abs=0`，3,840 个结果逐元素相等，保护区和输入未改写。原始回执见 `evidence/M205/`。
