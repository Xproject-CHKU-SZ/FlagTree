**FP16 和 BF16 行和可能混入上轮残留值。**

**定位**　短 DMA 只写有效前缀，忽略描述符指定的填充值（`LoadStoreOpToLLVM.cpp`）。

**修复建议**　等搬运完成后，按描述符用零或 NaN 补齐尾部。

**对照结果**　两种精度的错行各从 600 降至 0。回归 7/29 → 29/29。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U26c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python -m pytest -q test_xpu_descriptor_lm_padding.py
```

</details>
