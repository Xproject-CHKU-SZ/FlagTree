关联 Issue　#2014

当一行 FP32 输入有很大的公共偏移时，教程直接累加原值求均值，会丢掉部分行内差异。均值的舍入误差随后传入方差和归一化输出。

## 修改内容

- `05-layer-norm.py` 的前向内核以每行首元素为原点，只累加有效列相对原点的差值，掩码外的列仍贡献零。
- 方差和归一化使用相对均值。写回 `Mean` 时加回原点，保留原均值接口。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `6478b4d52`](https://github.com/f-zhaoweiming/FlagTree/commit/6478b4d52c59f06167d26c6fe3ff7c1ee1ccf6f0)。

- 用 512 × 1024 的高偏移 FP32 输入对照 CPU FP64，按 `atol = rtol = 0.0003` 逐项检查。恒等仿射下超差数从 191 降到 0，最大绝对误差从 0.000345 降到 0.00000124。
- 随机仿射下两版均无超差。

改动位于公共教程，上述历史验证覆盖 KL3 上的 FP32 前向，未覆盖反向和其他后端。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 1/1 通过。主机 1/1 通过。

**低精度补测在对齐配置下 4/4。** 同一张 P800、同一套 XPyTorch `XMLIR--973b654ed-dev+2026091814`、XHPC 70600918，在启动前移除 `XMLIR_LAYER_NORM_ALIGN_GPU` 时 0/4。原生 LayerNorm 逆标准差有 52/64 行超差。独立进程打开对齐后为 0/64 行。编译输出对 P800 eager FP32 的超差数从 14,113/65,536 降为 0，最大绝对差 5.72×10⁻⁶。

使用 16×1024 原始高偏置输入，ε=0.001，种子 61。FP16、BF16 各测恒等和随机仿射。写回前 FP32 值按 `atol=rtol=0.003` 核对 eager，按 `0.0003` 核对 CPU FP64 公式转 FP32。输入、仿射参数、编译前向和低精度写回的哈希不变，保护区和逐位舍入检查通过。此配置影响原生参考路径。未修改全局 SDK，旧运行库及其他形状仍需分别验证。

## 复现方法

下方历史附件用于 FP32。重跑上述补测时先选择相同 XPyTorch，再在 Python 启动前设置 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。未设置时保留为负对照。

[U20-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U20-repro.zip)

将 `FLAGTREE_SRC` 设为待测源码根目录，分别从两版源码提取前向内核，核对两种仿射设置的 `bad` 字段。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U20` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![LayerNorm 教程的均值误差的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U20.png)

</details>
