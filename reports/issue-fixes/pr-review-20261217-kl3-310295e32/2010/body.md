关联 Issue　#2000

同一地址先后使用不同掩码或填充值时，缓存可能返回旧值。实际搬运又会用逻辑行宽推算物理行首，并在无效位置覆盖预填值，因此仅修复缓存仍会读错数据。

## 修改内容

- `MemoryCache.cpp` 仅在同一基本块内复用操作数、掩码、填充值、类型和搬运属性一致的读取。遇到嵌套区域、潜在写入或释放时清空记录。
- `LoadStoreOpToLLVM.cpp` 在行距未知且一次搬运可能跨行时保留原始全局地址。`PredicateDMALayout.h` 将本地连续布局与全局地址步幅分开处理。
- `OtherSim.cpp` 对逐列不同的填充值写入完整张量，搬运时按原始谓词跳过无效位置。

与 #1998 都修改了掩码读取。合并时需同时核对预填值、物理行距以及零字节搬运保护。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `32e1c58d9`](https://github.com/f-zhaoweiming/FlagTree/commit/32e1c58d9e1c968344992fec32ab11a761d6814e)。

- 同址读取在基线和仅修复缓存时均为 0/12，仅修复搬运时为 3/12，整合后为 12/12。
- 主机变换和二进制检查由 32/90 提升到 90/90，实卡搬运回归由 52/233 提升到 233/233。
- 套件覆盖 FP16、BF16、FP32、INT8、INT32 和布尔类型。

与 #1720 重叠的部分是掩码读取的填充值保留，本次另覆盖同址异掩码复用、物理行距及逐列回填。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 245/245 通过。主机 90/90 通过。

## 复现方法

[kl3-masked-loads-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/kl3-masked-loads-repro.zip)

在 `kl3-masked-loads-repro.zip` 解压目录运行。前两项检查编译变换与二进制，后两项检查实际读数和搬运结果。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_cache_pass.py
python3 -m pytest -q test_row_loads.py -k predicated_binary
python3 -m pytest -q test_row_loads.py -k predicated_values
python3 -m pytest -q test_dma_unknown_row_pitch.py test_gm_masked_reduction.py test_predicate_dma.py test_xpu_masked_dma.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `M128` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![掩码读取复用与物理行距的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/M128.png)

</details>
