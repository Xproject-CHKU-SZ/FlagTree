# [LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial

**修改**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**原因与影响**　`05-layer-norm.py`　教程前向直接累加带大偏置的 FP32 输入。均值误差传入方差，归一化结果超差。

**历史对照**　相同的 524,288 个元素与 CPU FP64 比较，恒等仿射超差 191 → 0，随机仿射均为 0。恒等仿射最大绝对误差 3.45×10⁻⁴ → 1.24×10⁻⁶。

只测教程前向。原生 XDNN 的分块 Welford 单独评估。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 同一构建中对照教程原式与中心化前向

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U20.patch`。源码树为 `82ea5f44c8c0150c44c2b40a0a33fa13abab88b9`。

同一运行库分别抽取原教程和候选前向。恒等仿射超差 191 → 0，随机仿射 0 → 0。参照为 CPU FP64。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```

</details>
