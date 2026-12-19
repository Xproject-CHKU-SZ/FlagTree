关联 Issue　#1988

在 3840 × 15 的 FP16 掩码 Softmax 中，总元素数能被向量宽度整除，每行却装不下一个完整向量，编译器可能生成零宽张量。多行 DMA 共用逻辑宽度时，行距或末行掩码的差异还可能导致越界写入。

## 修改内容

- `TileAnalysis.cpp` 要求总元素数和末维长度都能被向量宽度整除，避免按整块数据推断单行可以容纳的向量数。
- `CoreTiling.cpp` 在多行 DMA 遇到行数超过核数的二维 `i1` 掩码时，改为每核一行，保留各行地址和边界判断。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `5db72807f`](https://github.com/f-zhaoweiming/FlagTree/commit/5db72807fb205a980e4b0157498eacb87e0a3e1b)。

- 主机编译由 36/42 提升到 42/42，独立短行实卡测试由 4/31 提升到 31/31，覆盖 FP16、BF16 和 FP32。
- 6 组写入轨迹均无漏写或越界写入，行尾保护区保持原值。

行距和原地写回的新增组合回归单列在 #2044 中。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 31/31 通过。主机 42/42 通过。

与 #2044 同时启用，带填充行距和原地 Softmax 各通过 24/24。两个组合套件计入 #2044。

## 复现方法

[M197-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M197-repro.zip)

在 `M197-repro.zip` 解压目录中运行，最后一步核对写入轨迹和保护区。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_short_rows.py
python3 -m pytest -q test_row_loads.py -k short_row
python3 -m pytest -q test_short_probe.py
python3 check_trace.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M197` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![短行向量宽度与 DMA 边界的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M197.png)

</details>
