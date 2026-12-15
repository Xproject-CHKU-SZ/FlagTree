# [BACKEND] Honor descriptor padding for short cluster GM-to-LM copies

> 官方独立验证通过。短簇复制与填充 29/29。原大输入 FP16、BF16 均为 0 错行。 [逐 PR 回执](../evidence/pr-verification/U26c/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　短 DMA 只写有效前缀，忽略描述符指定的填充值。FP16 和 BF16 行和可能混入上轮残留值。

**历史对照**　两种精度的错行各从 600 降至 0。回归 7/29 → 29/29。

仅覆盖主机描述符的零或 NaN 尾部填充。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```

**验证依据**　[U26c](../evidence/U26c.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U26c.patch`。

[应用清单](../series/U26c.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U26c.patch](../patches/U26c.patch) SHA-256 `d848efd7ee452ff063aaa7b0d96f4c6bb4f101476cf267b5fa191192dec1ad7a`

</details>
