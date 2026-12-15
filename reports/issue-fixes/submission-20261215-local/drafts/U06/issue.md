**多行仿射归一化可能误用首行分母。**

**定位**　归约结果紧密存放，下游却按固定行距取数（`SDNN 行缓冲`）。

**修复建议**　统一读写行距，逐行读取分母，再验证单行和乘倒数变体。

**复现结果**　原版最大绝对误差为 SDNN 11.80043、cluster 1.91×10⁻⁶。组合版仍有错值。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

**本地候选**　P47 与 N47 已过 36 组仿射和 34 组宽度。4 组 2048 列 BF16 仍偏离 FP32 参考，累计补丁待拆分。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
