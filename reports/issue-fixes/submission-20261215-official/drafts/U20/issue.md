### 问题定位
教程前向直接累加带大偏置的 FP32 输入。

### 错误后果
均值误差传入方差和归一化结果。

### 如何解决
建议先按行减去首元素，再计算均值和方差，保存均值时加回偏移。本次仅覆盖教程前向。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 同输入对照两版教程前向。对照 CPU FP64，恒等仿射下 524,288 个值中超差数 191 → 0。随机仿射两版均为 0。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```

</details>
