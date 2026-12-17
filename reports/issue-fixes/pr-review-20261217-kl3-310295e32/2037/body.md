关联 Issue　#2014

当一行 FP32 输入有很大的公共偏移时，教程直接累加原值求均值，会丢掉部分行内差异。均值的舍入误差随后传入方差和归一化输出。

## 修改内容

- `05-layer-norm.py` 的前向内核以每行首元素为原点，只累加有效列相对原点的差值，掩码外的列仍贡献零。
- 方差和归一化使用相对均值。写回 `Mean` 时加回原点，保留原均值接口。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `6478b4d52`](https://github.com/f-zhaoweiming/FlagTree/commit/6478b4d52c59f06167d26c6fe3ff7c1ee1ccf6f0)。

- 用 512 × 1024 的高偏移 FP32 输入对照 CPU FP64，按 `atol = rtol = 0.0003` 逐项检查。恒等仿射下超差数从 191 降到 0，最大绝对误差从 0.000345 降到 0.00000124。
- 随机仿射下两版均无超差。

改动位于公共教程，实测范围为 KL3 上的 FP32 前向，未覆盖反向和其他后端。

## 复现方法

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
