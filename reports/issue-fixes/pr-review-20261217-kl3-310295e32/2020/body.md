关联 Issue　#2006

二维逐点核按列分工时，如果行宽小于核数，超出逻辑列范围的核仍会执行内存访问。例如 64 个核处理 16 列时，部分核可能写出行尾。

## 修改内容

- 在 `CoreTiling.cpp` 的 `groupShortPointwiseRows` 中检查同宽二维浮点逐点计算。列数大于 1 且小于核数，最大行数至少为核数且能被核数整除时，按核数分组并沿行分工。
- 保留非默认分组和自动分块策略。混合列宽、高于二维的张量、归约、扫描和矩阵乘均沿用原逻辑。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `48ea2e5f3`](https://github.com/f-zhaoweiming/FlagTree/commit/48ea2e5f362a5b58d6fc7ec9cf5fdc17a2b1fee4)。

- 主机分工检查由 5/25 提升至 25/25，覆盖 64 行、列宽 2、8、16、32、64，包含行宽等于核数的对照。
- 修复版实卡 25/25 通过，逐项核对 FP16、BF16、FP32 输出和类型转换，并确认输入及两侧保护区保持不变。

基线只检查编译分工，实卡写回验证仅在修复版进行。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 25/25 通过。主机 25/25 通过。

## 复现方法

[M68-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M68-repro.zip)

先运行分工检查。第二条 pytest 命令只在修复版通过分工检查、设备已预留且原生自检通过后运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
python3 -m pytest -q test_short_device.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M68` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![短行逐点核分工的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M68.png)

</details>
