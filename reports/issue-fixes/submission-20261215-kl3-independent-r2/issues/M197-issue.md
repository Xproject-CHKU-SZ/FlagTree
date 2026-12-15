# [XPU] 短行 Softmax 向量宽度为零，跨行掩码还可能写越有效区域

> 关联 PR 的独立验证范围为 suite3 离线编译或 IR 42/42，rowguard 42/42，short 30/30，rowtrace 1/1。新组编译和数值各 21 项。旧组编译 21 项、数值 9 项。跟踪 1 项含 6 组，重叠编译项分列。 [独立回执](../evidence/pr-verification/M197/receipt.json)

**错误定位**　`TileAnalysis.cpp · WholeVectors / CoreTiling.cpp`　元素总数可整除向量宽度时，单行仍可能装不下一个向量。多行 DMA 共用逻辑宽度还可能丢掉尾列间距和末块行谓词。

**影响**　3840×15 的 FP16 掩码 Softmax 可能生成零宽向量。仅限制向量宽度仍可能改动行尾和保护区。

**修复建议**　保留每核元素数检查，要求已知的最后一维可整除向量宽度。遇到首维超过核数的二维 i1 搬运掩码时将每核行数限制为 1。

**对照结果**　原版短行二进制生成 18/21。CorrectRows 新测试的编译检查 21/21，P800 实卡数值及保护区 21/21，覆盖 FP16、BF16、FP32 和 3840×15。原测试中的编译检查 21/21、实卡数值 9/9。另核对 6 组 FP32 跟踪记录，数值错误、填充改写、漏写和尾部改写均为 0。

两套编译用例重叠，分别列示。跟踪脚本写出 extra.json，需核查计数。仅验证所列内核，未测性能和整模。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · CorrectRows 独立构建

<details>
<summary>复现步骤</summary>

解压 `M197-repro.zip`，在对应的 KL3 隔离构建和已租用的健康设备上执行。切换构建时换用空缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_short_rows.py
python3 -m pytest -q test_row_loads.py -k short_row
python3 -m pytest -q test_short_probe.py
python3 check_trace.py
```

**验证依据**　[M197](../evidence/M197.json)　·　[分项记录](../results.csv)

</details>
