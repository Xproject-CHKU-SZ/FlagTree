关联 Issue　#2003

从文件编译 IR 时，首轮编译会原地改写模块。若栈用量超限，重试拿到的是已改写的模块。预算按整数折半还可能从 24 直接降至 12，跳过原本只判断等于 16 的停止条件。

## 修改内容

- `compiler.py` 的 `IRSource.make_ir` 首次仍使用已解析模块，重试时从参与哈希计算的源文本重新解析。即使原文件被替换，编译内容也与缓存键一致。
- 将下一轮预算限制为 `max(16, budget // 2)`。当前预算已小于或等于 16 且仍超限时，终止重试并明确报错。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `23d2f97d2`](https://github.com/f-zhaoweiming/FlagTree/commit/23d2f97d27514981a97971916da67beff50f46c0)。

- 主机测试由 1/8 提升至 8/8。四种输入类型在首轮失败后替换原文件，验证重试模块彼此独立且源哈希不变。
- 另四项检查 16、24、63、128 四种初始预算。例如 63 依次降到 31 和 16，仍超限时按预期退出。
- 修复版在 P800 上完成 FP16、BF16 和 FP32 读写，3/3 通过。

主机套件通过模拟栈超限验证重试逻辑，实卡结果仅覆盖加载和读写。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。主机 8/8 通过。

## 复现方法

[M168-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M168-repro.zip) · [M168-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M168-precision.zip)

在安装了待测 XPU 编译器的主机上运行。该重试套件无需设备。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_ir_retry.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M168` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![IR 重试与缓冲预算下限的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M168.png)

</details>
