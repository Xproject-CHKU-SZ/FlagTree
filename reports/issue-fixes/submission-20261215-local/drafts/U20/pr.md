**修改**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**原因**　教程前向直接累加带大偏置的 FP32 输入（`05-layer-norm.py`）。均值误差传入方差，归一化结果超差。

限教程前向。F28 是 XDNN 原生路径的分块 Welford 方案，两者没有同条件设备计时。

**验证**　恒等仿射的 524,288 项相对 CPU FP64 超差 191 → 0。随机仿射两版均为 0。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```

</details>
