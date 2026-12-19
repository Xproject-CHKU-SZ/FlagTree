关联 Issue　#2007

KL3 的标量 `tanh` 通过指数求商，大输入或无穷输入可能得到 NaN。接近零时，指数表达式中的相减会损失有效位，极小值和负零也可能被舍去。

## 修改内容

- 在 `trigonometric.xpu` 的标量和向量实现中，绝对值不超过 `2⁻¹²` 时原样返回输入，保留正负零和次正规数。
- 标量 `tanhf` 在绝对值达到 16 时直接返回带符号的 1。向量 `vtanhf` 在绝对值不超过 1/16 的近零区间使用五次奇多项式，其他区间沿用原计算。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `70d041577`](https://github.com/f-zhaoweiming/FlagTree/commit/70d04157747c20dabf6774797e9dab0370a1038a)。

- 两版离线检查均为 1/1。普通与 TLE 路径分别测试默认和关闭向量化的配置，实卡由 0/4 提升至 4/4。
- 测试覆盖所有 FP16 编码扩为 FP32 后的值、分支阈值相邻值和非有限值，逐位核对极小输入。全部 BF16 编码扩为 FP32 后的补测通过 1/1。

此处验证 FP32 计算，#1995 也包含相同的 FP32 数值修正，并另行处理低精度重载和链接。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 5/5 通过。主机 1/1 通过。另有 1 项补测通过，包含重复覆盖时单独计数。

2026 年 12 月 18 日在整合版上直接发射 FP16 tanh，块宽 256，覆盖全部 65,536 种 FP16 输入位型。对 P800 eager FP32 和 CPU FP64 无超差，零符号、极小值、饱和及非有限分类正确。与 CPU FP64 舍入结果有 10 个有限值位型不同，均在 FP16 相对误差阈值内。#1995 和 #2021 共用这项实测。

## 复现方法

[U05-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U05-repro.zip) · [U05-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U05-precision.zip)

使用 KL3 设备分别运行两版测试，并确认四种配置均实际执行。其他目标会跳过该套件。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_tanh_saturation.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U05` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![FP32 tanh 饱和与极小输入的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U05.png)

</details>
