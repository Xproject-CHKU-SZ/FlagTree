关联 Issue　#1989

私有本地内存（LM）分块后，写入掩码仍沿用原布局，导致 6 个用例无法编译。即使改用 `tl.where`，宽 256 和 512 的行和也可能出错，原因包括 BF16 通道重排和同步 DMA 复用尚未完成写入的缓冲区。

## 修改内容

- `TLECoreTiling.cpp` 只在私有 LM 写入点转换掩码布局，保留同一谓词的其他使用点。
- `Vectorize.cpp` 对依赖通道索引的选择操作保持加载顺序，跳过无法逐元素判断掩码的打包写入。
- `LoadStoreOpToLLVM.cpp` 逐元素保护私有 LM 写入，缓冲区按 64 字节对齐，仅在同步 DMA 写入私有 LM 前插入 `mfence`。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `f93d2ea18`](https://github.com/f-zhaoweiming/FlagTree/commit/f93d2ea1896232a390a3adf34766c1afa08ec128)。

- 主机编译由 6/12 提升到 12/12。基线实卡原例通过 2/12，4 个 `select` 对照的最大绝对误差为 1207 至 2316。
- 独立补丁的扩展套件通过 88/88，涵盖边界保护和连续更换输入。宽 128、256、512 的 FP32 补测通过 6/6。
- 含列归约改动的另一种补丁顺序单独通过 80/80。

连续更换输入的 8 组用例只在独立补丁上执行，组合回归未覆盖这 8 组。

## 复现方法

[U26h-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U26h-repro.zip) · [U26h-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U26h-precision.zip)

在 `U26h-repro.zip` 解压目录中运行。首个 pytest 命令可在基线上复现编译失败，最后一组检查连续更换输入。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_local_store.py -k test_binary
python3 -m pytest -q test_local_store.py test_tile_rows.py test_edges.py -k 'not test_binary'
python3 -m pytest -q test_tle_masked_lm.py
python3 -m pytest -q test_repeat_rows.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U26h` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![私有 LM 掩码写入与同步顺序的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U26h.png)

</details>
