关联 Issue　#2004

多结果归约按尾块第一个元素的掩码决定整段是否执行，可能计入无效元素，也可能让无有效输入的核跳过合并。例如一行 257 个有效元素会被计成 258 个，进而改变均值和方差。

## 修改内容

- `Mask.cpp` 在把掩码改写为连续搬运长度之前，识别后续多结果归约。在未启用 `isUseMaskZero` 时，保留对应 DMA 的逐元素谓词，让空核以零计数参与合并。
- 保留未分配行的向量边界保护，阻止无效行写回。新增切片测试检查 FP16、BF16 和 FP32 的结果与计数。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `b12a99ade`](https://github.com/f-zhaoweiming/FlagTree/commit/b12a99ade65fd6e0aa6b3fa124d2bf2779ddead7)。

- 独立补丁的实卡套件由 15/60 提升至 60/60，其中空核用例由 3/18 提升至 18/18。两版离线检查均为 6/6。
- 另做同卡组合对照，保留原有 SDNN 行修复，仅增加本补丁及测试，空核用例由 3/18 提升至 18/18，行仿射仍为 27/27。

本项覆盖多结果归约的尾部和空核，#1998 已包含这部分改动，并额外处理周期掩码和扫描。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 60/60 通过。主机 6/6 通过。另有 18 项补测通过，包含重复覆盖时单独计数。

## 复现方法

[M175-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/M175-repro.zip) · [empty-cores-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/empty-cores-repro.zip)

在 `M175-repro.zip` 解压目录用相同输入比较计数、输出与保护区。另在 `empty-cores-repro.zip` 解压目录执行 `python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral` 检查空核。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_d05_moments.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M175` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![多结果归约与空核计数的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M175.png)

</details>
