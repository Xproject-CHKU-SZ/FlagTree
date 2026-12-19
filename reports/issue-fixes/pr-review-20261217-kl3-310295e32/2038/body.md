关联 Issue　#2015

在 KL3 上，公开的 `libdevice.exp2` 对正溢出返回零，常用区间又依赖软件双精度运算，拖慢了使用该函数的 SiLU。

## 修改内容

- `trigonometric.xpu` 中的 `exp2f` 对 `x >= 128` 直接返回正无穷。
- 在 `-126 <= x < 127` 内拆分整数与小数部分，使用 FP32 融合乘加求八次多项式，再乘以 2 的整数次幂。其他边界输入保留原处理逻辑。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `df0d71761`](https://github.com/f-zhaoweiming/FlagTree/commit/df0d717614e712e7f9766911f2c37f6f4516c9dc)。

- 589,848 个测试值中，非有限值分类错误从 9,218 降到 0。修复后双方均为有限值的结果相差至多 1 ULP。
- 另将全部 BF16 编码转为 FP32 核对，实卡 1/1。
- 在同一进程交替切换两版设备位码，20 轮 SiLU 计时中修复版每轮都更快，中位耗时从 15,548.32 µs 降到 795.35 µs。

计时对象是调用公开 `exp2` 的 SiLU。FP16 和 BF16 编码均先扩展到 FP32，再核对结果。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。主机 1/1 通过。另有 2 项补测通过，包含重复覆盖时单独计数。

同进程替换设备位码，20 轮 SiLU 的基线和整合版耗时中位数分别为 15552.53 和 798.01 µs。

## 复现方法

[U24-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U24-repro.zip) · [U24-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U24-precision.zip)

第一条 pytest 命令检查数值。第二条用于计时，需先按包内说明配置 `FLAG_FILL_BASE_BC`、`FLAG_FILL_CANDIDATE_BC` 和 `FLAG_FILL_RESULT`。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_public_exp2.py
python3 -m pytest -q test_silu_same_process.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U24` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![FP32 exp2 溢出与性能的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U24.png)

</details>
