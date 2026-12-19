关联 Issue　#2013

KL3 的通用路径逐块搬运和计算连续 FP32 激活，未利用计算当前块时预取下一块的机会。对 4,194,304 个元素执行 sigmoid，原实现的同卡中位耗时为 114.70 µs。

## 修改内容

- `CoreTiling.cpp` 在拆分核间偏移前识别连续的 sigmoid 和 SiLU，保留原表达式的运算顺序。
- `LoopGrid.cpp` 交替使用两块本地缓冲区，计算一块时预取下一块。输入输出重叠、网格过小或尾块不完整时使用原路径。
- `compiler.py` 将 `dense_activation` 纳入缓存键，重新调参时清除旧的分块方案。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `77f5890ba`](https://github.com/f-zhaoweiming/FlagTree/commit/77f5890ba3d2410a5b61a775647b358700fb5fa5)。

- 实卡回归从 18/43 提升到 43/43。基线有 21 项不识别新选项，4 项缺少分块元数据。离线检查两版均为 5/5。
- 同卡各采样 16 次，FP32 sigmoid 中位耗时从 114.70 µs 降到 82.89 µs。修复版与同轮 eager 输出的最大绝对差为 0。

同轮 eager 为 70.63 µs，仍快于修复版。该计时仅覆盖连续 FP32 sigmoid。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 44/44 通过。主机 5/5 通过。另有 6 项补测通过，包含重复覆盖时单独计数。

连续 FP32 sigmoid 同卡采样，整合版中位耗时 84.23 µs，eager 为 73.63 µs。

## 复现方法

[U19-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U19-repro.zip)

在解压目录运行，检查 `max_abs` 及 `samples_us`，每条计时路径至少保留 16 个样本。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python3 repro.py
python3 -m pytest -q test_dense_activation.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U19` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![连续 FP32 激活双缓冲的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U19.png)

</details>
