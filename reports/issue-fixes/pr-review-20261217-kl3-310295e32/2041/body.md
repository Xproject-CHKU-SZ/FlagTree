关联 Issue　#2024

每核处理 32 字节的 FP32 归约在三级流水下编译失败。轮转缓冲区位于地址空间 2，生成槽位地址时却把 `getelementptr` 的结果指针固定为地址空间 0。

## 修改内容

- `LoadStoreOpToLLVM.cpp` 中的 `XPUTLELocalPtrOpConversion` 直接复用当前缓冲区的 `lmPtrTy` 计算槽位地址。
- 保留 `slotTy`、`tleSlotIndex` 和流水级数，仅修正指针类型。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `defd97ade`](https://github.com/f-zhaoweiming/FlagTree/commit/defd97ade77f8483822d7b01d256ab282ef86667)。

- 列宽 8 和 16 各测一至三级流水。基线 FP32 有 1 个三级配置编译失败，修复后 6/6 均可执行，行和全部正确。
- FP16、BF16 输入采用 FP32 累加，同样的列宽和流水组合共 12/12 通过。

测试范围为两种列宽、一至三级流水及 FP32 累加的行归约。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 13/13 通过。主机 6/6 通过。

## 复现方法

[U27a-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U27a-repro.zip) · [U27a-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U27a-precision.zip)

在解压目录运行，检查 FP32 六种配置各自的 `bad` 字段均为 0。低精度输入见补充复现包。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U27a` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![流水缓冲区地址空间的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U27a.png)

</details>
