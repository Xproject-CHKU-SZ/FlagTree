关联 Issue　#2022

当复制范围越过描述符边界时，DMA 只覆盖有效前缀。私有本地内存尾部保留上一轮数据，后续归约会把这些旧值计入行和。

## 修改内容

- `specialize.cc`、`compiler.py` 和 `TLECoreTiling.cpp` 在描述符转换为基址前保留主机与核内描述符的 NaN 填充设置。
- `LoadStoreOpToLLVM.cpp` 分别记录每段容量和有效长度。仅在复制到私有本地内存且该段未填满时等待 DMA 完成，再补零或写入浮点 NaN，避免半字写入相互覆盖。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `3d9243ebe`](https://github.com/f-zhaoweiming/FlagTree/commit/3d9243ebe77023e6166e623bbd05c8866fab7189)。

- 两版离线检查均为 2/2。实卡回归从 7/29 提升到 29/29，覆盖 FP16、BF16、FP32 和 INT32。
- FP16、BF16 两组大输入的错误行数各从 600 降到 0。

填充只处理越过描述符边界的部分。异步复制的调用方仍须等待复制完成后再读数据。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 30/30 通过。主机 2/2 通过。

## 复现方法

[U26c-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U26c-repro.zip)

在解压目录运行，核对两个结果文件中的 `wrong` 均为 0，且均无 `error` 字段。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 large.py result-fp16.json float16
python3 large.py result-bf16.json bfloat16
python3 -m pytest -q test_xpu_descriptor_lm_padding.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U26c` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![短 DMA 后的描述符填充的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U26c.png)

</details>
