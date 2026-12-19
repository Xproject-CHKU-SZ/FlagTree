关联 Issue　#1962

在 #1962 的可运行示例中，只应更新 8 × 8 窗口，部分计算核却向相邻区域写入。按静态宽度搬运没有排除超出当前切片的核，周期掩码压缩成单一长度后，屏蔽元素还会进入前缀扫描。

## 修改内容

- `LoadStoreOpToLLVM.cpp` 根据当前切片的形状和布局判断各核是否应执行 DMA，保留用户逐元素掩码和单维广播读取。
- `Mask.cpp` 保留周期掩码中的空洞，让无有效输入的计算核仍能参与多结果归约。`Legalize.cpp` 跨切片传递前缀。
- `UnrollControl.cpp` 对无法同步切分循环状态或嵌套 DMA 的区域保留原宽度，切片时同步重建常量类型。

#2018 的多结果归约修复已包含在此改动中。与 #2010 同时使用时，需要同时保留无效通道的 DMA 保护及逐列填充值。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `21f54d8d1`](https://github.com/f-zhaoweiming/FlagTree/commit/21f54d8d1489fe9ff055ff71e32c09f077b74d07)。

- 独立短块、扫描及归约实卡套件由 18/89 提升到 89/89，其中空核用例由 3/18 提升到 18/18，覆盖 FP16、BF16 和 FP32。
- 另在短块修复上追加跨列搬运补丁，组合对照通过 233/233。该对照未包含 #2010 的全部缓存改动。

这里只处理 #1962 示例运行后的窗口外写入，原帖的编译失败仍需单独确认。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 89/89 通过。

与 #2046 的 24 个组合共发射 96 次。宽度 16、32、64、128 下均未发现结果错误或保护区改写。该组计入 #2046。

## 复现方法

[D05-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/D05-repro.zip) · [M128-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M128-repro.zip)

以下命令在 `D05-repro.zip` 解压目录运行。`M128-repro.zip` 仅用于另行验证跨列组合。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_expanded.py test_tile.py
python3 -m pytest -q test_d05_moments.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `D05` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![窄块写回与周期掩码的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/D05.png)

</details>
