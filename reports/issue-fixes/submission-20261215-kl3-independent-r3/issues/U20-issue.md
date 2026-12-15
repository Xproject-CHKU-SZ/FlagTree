# [Tutorial] FP32 LayerNorm 对高偏置输入的前向结果超差

> 官方独立验证通过。同一运行库分别抽取原教程和候选前向。恒等仿射超差 191 → 0，随机仿射 0 → 0。参照为 CPU FP64。 [逐 PR 回执](../evidence/pr-verification/U20/receipt.json)

**错误定位**　`05-layer-norm.py`　教程前向直接累加带大偏置的 FP32 输入。

**影响**　均值误差传入方差，归一化结果超差。

**修复建议**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**对照结果**　相同的 524,288 个元素与 CPU FP64 比较，恒等仿射超差 191 → 0，随机仿射均为 0。恒等仿射最大绝对误差 3.45×10⁻⁴ → 1.24×10⁻⁶。

只测教程前向。原生 XDNN 的分块 Welford 单独评估。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 同一构建中对照教程原式与中心化前向

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```

**验证依据**　[U20](../evidence/U20.json)　·　[分项记录](../results.csv)

</details>
