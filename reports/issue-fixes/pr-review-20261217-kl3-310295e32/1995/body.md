关联 Issue　#1990

直接调用 `hvtanh` 时，后期链接可能混入其他计算目标的设备库。即使链接成功，两个半向量仍会误算余弦。常规路径还缺少可靠的 FP16、BF16 数学重载。

## 修改内容

- `compiler.py` 按 `is_sdnn` 选择设备库，让 LLVM 链接与后续直接调用共用同一组候选库。
- `trigonometric.xpu` 让 `hvtanh` 的高低半向量都调用 `vtanhf`，并处理标量饱和、极小值及向量在零附近的精度损失。
- `libdevice.py` 将 FP16、BF16 的 `tanh` 和 `erf` 提升到 FP32 计算，再将结果舍入到输入类型。

#2021 先处理 FP32 饱和和极小值。本文在同一测试文件中增加 FP16、BF16 用例，并修正链接和重载。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `5648d7748`](https://github.com/f-zhaoweiming/FlagTree/commit/5648d77481230ef93c9e6834b9dd128175646e0d)。

- 直接调用在基线与仅修数学实现时均链接通过 0/3。仅修选库后链接通过 3/3，实卡数值仍为 0/3。
- 整合后链接通过 3/3，主机重载检查通过 6/6，实卡直接调用通过 3/3，常规路径通过 8/8。

旧版 FP16 回读曾报错 716，本轮未重放该异常内核。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 11/11 通过。主机 9/9 通过。

2026 年 12 月 18 日在整合版上直接发射 FP16 tanh，块宽 256，覆盖全部 65,536 种 FP16 输入位型。对 P800 eager FP32 和 CPU FP64 无超差，零符号、极小值、饱和及非有限分类正确。与 CPU FP64 舍入结果有 10 个有限值位型不同，均在 FP16 相对误差阈值内。#1995 和 #2021 共用这项实测。

## 复现方法

[kl3-raw-tanh-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/kl3-raw-tanh-repro.zip)

在 `kl3-raw-tanh-repro.zip` 解压目录运行。基线只做主机和离线检查，最后两项仅在整合修复版上运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_math_overloads.py
python3 offline.py M194
# 以下两项仅在整合修复版上运行
python3 -m pytest -q test_raw_target_tanh.py
python3 -m pytest -q test_kl3_tanh_saturation.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M174` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![设备库选择与低精度数学重载的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M174.png)

</details>
