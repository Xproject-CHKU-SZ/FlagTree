关联 Issue　#2002

KL3 标量 `erf` 把 `-0.0` 算成了 `+0.0`。此外，多项式中的 `1.0` 将倒数计算提升到 FP64，触发了软件双精度除法。

## 修改内容

- `trigonometric.xpu` 的 `erf(float)` 在取绝对值前直接返回零输入，保留符号位。
- 将倒数表达式中的两个常量改为 `1.0f`，使除法与向量实现一样使用 FP32。回归测试在可读取 LLVM IR 时检查是否仍有 `fdiv double`。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `87c353bab`](https://github.com/f-zhaoweiming/FlagTree/commit/87c353babc032f36e37a6ca02ee25b426bfc27e4)。

- 实卡数值测试由 0/1 提升至 1/1。遍历 65,536 种 FP16 编码并扩为 FP32，以 CPU FP64 为参考，另查正负零、无穷及 NaN。全部 BF16 编码扩为 FP32 的补测也通过 1/1。
- 同一进程交替运行两版设备库，输入为 65,536 个 FP32 值。20 轮中修复版均更快，耗时中位数从 319.29 µs 降至 283.96 µs。

计时仅覆盖单个标量 erf 内核，低精度编码用于构造 FP32 测试输入。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。主机 1/1 通过。另有 2 项补测通过，包含重复覆盖时单独计数。

同进程切换基线与整合版设备位码，20 轮标量 erf 的耗时中位数分别为 323.26 和 279.37 µs。

## 复现方法

[M139-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M139-repro.zip) · [M139-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M139-precision.zip)

在 KL3 上运行标量测试。复核性能时，按包内说明向 `replay_erf_pair.py` 分别传入基线和候选设备库的位码路径。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_scalar_erf.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M139` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![标量 erf 精度与负零的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M139.png)

</details>
