**修改**　在 `Mask.cpp` 将比较条件折叠成长度之前，检查后续多结果归约。对可能改变参与归约元素的尾部条件保留逐元素掩码，继续用行边界保护无效行。

**原因**　整段跳过会把空核计入样本，改变 Welford 的均值和中心平方和。修正搬运行列范围无法恢复已经丢失的尾部条件。

**验证**　以相同的 Rscan 构建为基准，只加入本补丁。切片从 0/18 恢复到 18/18，跨精度从 12/24 恢复到 24/24。计数错误 759 → 0，输出超差 167,409 → 0，无效行未被改写。

**范围**　独立补丁仅改 `Mask.cpp`，在原版及 19 项组合上均可应用。实卡记录来自上述配对实验，独立构建仍待复测。

<details>
<summary>在 P800 KL3 上复现</summary>

使用 [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) 对应的 XPU 构建，解压 `M175-repro.zip`。在解压目录对每个构建分别执行以下命令，每轮使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_sliced_reduction_dma.py test_mixed.py
python3 -m pytest -q test_d05_moments.py
```

首条命令含 18 组切片和一个汇总 24 个子例的测试。第二条核对同批输入的输出、计数和尾部，另存 `extra.json`。两条命令分别执行，保留每轮结果。对照时固定输入种子 463，使用 FP32、FP16 和 BF16 输入，按实际操作数复算设备 eager FP32 与 CPU FP64。

</details>
