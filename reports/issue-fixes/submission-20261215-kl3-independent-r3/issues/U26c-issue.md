# [XPU DMA] 行尾短拷贝留下旧数据，FP16/BF16 行和错误

> 官方独立验证通过。短簇复制与填充 29/29。原大输入 FP16、BF16 均为 0 错行。 [逐 PR 回执](../evidence/pr-verification/U26c/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`LoadStoreOpToLLVM.cpp`　短 DMA 只写有效前缀，忽略描述符指定的填充值。

**影响**　FP16 和 BF16 行和可能混入上轮残留值。

**修复建议**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**对照结果**　两种精度的错行各从 600 降至 0。回归 7/29 → 29/29。

仅覆盖主机描述符的零或 NaN 尾部填充。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```

**验证依据**　[U26c](../evidence/U26c.json)　·　[分项记录](../results.csv)

</details>
