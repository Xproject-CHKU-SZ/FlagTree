### 问题定位
FP32 tanh 的指数商在饱和区溢出，在零附近相减丢失精度。

### 错误后果
大输入可能得到 NaN，极小值或负零丢失。

### 如何解决
建议饱和时返回带符号的 1，极小值原样返回，小幅向量用五次多项式。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。标量与向量的饱和、小输入和带符号零用例 0/4 → 4/4。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_kl3_tanh_saturation.py
```

</details>
