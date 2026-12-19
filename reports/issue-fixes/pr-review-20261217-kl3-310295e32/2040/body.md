关联 Issue　#2023

对 8 × 1024 的矩阵沿轴 0 求和，输出应保留 1024 列。原向量化逻辑沿末维合并了属于不同输出列的通道，只剩 128 个槽，导致布局校验失败。

## 修改内容

- `TileAnalysis.cpp` 与 `UnrollControl.cpp` 仅对末轴归约合并横向通道，逐列归约保留独立输出。
- `ReductionScratch.h` 统一计算归约暂存区形状，让内存分配和 LLVM 读写使用一致的槽数。
- 二维 TLE 复制和计算采用一致的列分配。`RematerializeIndex.h` 在使用点按目标布局重建无副作用的整数索引，避免搬移内存读取。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `7326cc874`](https://github.com/f-zhaoweiming/FlagTree/commit/7326cc874dbe2c5953a7961c718052e8926ba637)。

- 主机检查从 3/6 提升到 6/6，离线探针两版均为 2/2。
- 修复后的实卡回归 138/138，覆盖普通和 TLE 逐列归约、带行距写回，以及 FP16、BF16 和 FP32 输入。

这组验证覆盖二维列归约，未覆盖嵌套 Welford。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 138/138 通过。主机 8/8 通过。

## 复现方法

[U26e-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U26e-repro.zip)

在解压目录使用 KL3 构建，将普通归约、暂存区分配和 TLE 归约三个测试文件一并运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U26e` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![普通与 TLE 逐列归约的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U26e.png)

</details>
