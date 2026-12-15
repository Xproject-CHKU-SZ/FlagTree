# [BACKEND] Honor descriptor padding for short cluster GM-to-LM copies

**修改**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**原因与影响**　`LoadStoreOpToLLVM.cpp`　短 DMA 只写有效前缀，忽略描述符指定的填充值。FP16 和 BF16 行和可能混入上轮残留值。

**历史对照**　两种精度的错行各从 600 降至 0。回归 7/29 → 29/29。

仅覆盖主机描述符的零或 NaN 尾部填充。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U26c.patch`。源码树为 `e143f8e08aa9ff738b44b885bfc2b4bebcba64e2`。

短簇复制与填充 29/29。原大输入 FP16、BF16 均为 0 错行。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```

</details>
