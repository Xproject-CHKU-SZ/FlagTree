### 问题定位
短 DMA 只写有效前缀，忽略描述符指定的尾部填充。

### 错误后果
FP16 和 BF16 行和会混入上次留下的数据。

### 如何解决
建议等短搬运完成，按描述符设置用零或 NaN 补齐尾部。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。FP16 和 BF16 各从 600 个错行降至 0，填充回归 7/29 → 29/29。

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
