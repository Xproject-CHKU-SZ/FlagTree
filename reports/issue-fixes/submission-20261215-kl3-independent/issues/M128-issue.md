# [XPU] 跨列掩码及未知行距读错数据，补充 #1720 和 #1954 未覆盖的反例

> 关联 PR 的独立验证范围为 构建、加载，套件见实卡栏，R128 221/221，pr1720 12/12。采用 R128 221 项与 pr1720 12 项，覆盖 M129 和 M156。不叠加上游补丁。 [独立回执](../evidence/pr-verification/M128/receipt.json)

**错误定位**　`LoadStoreOpToLLVM.cpp · XPUGM2LMOpConversion / PredicateDMALayout.h`　跨列读取紧密写入本地后，消费者仍可能按全局步幅取值。假谓词搬运会覆盖回填，未知行距还可能把物理行首按逻辑列宽对齐。

**影响**　输出可无报错地读错元素。带填充的投影与转置后保留 47 列的复制均需检查实际行首。

**修复建议**　分别处理全局地址与本地步幅，按原谓词保护搬运，保留非均匀回填。跨行且行距未知时按实际地址读取。

**对照结果**　P800 KL3 同名用例逐项比对，原版 52/233，#1720 本地移植版与 #1954 各 82/233。两者都通过运行时谓词 12/12，重复物理步幅 6/42、跨列读 0/27、掩码求和 16/32、未知行距 48/120。独立修订 R128 分两次通过 221/221 和 12/12。

#1720 在原基线上可应用，在 c4133920e 上有上下文冲突。Port1720 移植其 i1 谓词分支，复用已有步幅声明。#1954 直接保护逐 lane 搬运并在假谓词时选零长度。两者都未处理全部本地布局、跨行地址及回填问题。已有其一时只取对应增量，勿叠加两个上游补丁。未复测原投影模型。 #1707 的本地标题涉及掩码消费者，当前主张限于上述 GM2LM 布局与物理地址反例。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立修订与两份本地 PR 差异对照

<details>
<summary>复现步骤</summary>

解压 `M128-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_dma_unknown_row_pitch.py test_gm_masked_reduction.py test_predicate_dma.py
python3 -m pytest -q test_xpu_masked_dma.py
```

**验证依据**　[M128](../evidence/M128.json)　·　[分项记录](../results.csv)

[逐例对照](../overlap.md)

</details>
