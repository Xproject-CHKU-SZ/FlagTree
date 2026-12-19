关联 Issue　#2009

在线 Softmax 跨块累计行分母后，循环传出的值可能无法再追溯到原始行索引。此时 `CoreTiling` 为写回基址和偏移分配了不同布局，编译在 `tt.addptr` 校验时中止。

## 修改内容

- `CoreTiling.cpp` 仍优先从写回值反向查找 `MakeRangeOp`。仅当这一步失败且写回值是一维张量时，再从 `lm2gmOp.getPtr()` 追踪实际偏移的来源。
- 两条路径都找不到索引时保持原处理，不改变更高维写回的布局推断。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `0f0d8431d`](https://github.com/f-zhaoweiming/FlagTree/commit/0f0d8431df772e20d30d4b3d3a8bda2ffc6bcca9)。

- 原始一维 IR 的离线编译由 0/1 提升至 1/1。二维分母变体实卡由 0/1 提升至 1/1，512 × 1024 输入的行分母对照 CPU FP64 无超差。
- 另用 FP16 和 BF16 输入转为 FP32 核对行分母，2/2 通过。

一维原例验证编译，实卡数值对照覆盖二维变体的行分母，未覆盖完整 Softmax 输出。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 3/3 通过。主机 1/1 通过。

## 复现方法

[U08a-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U08a-repro.zip) · [U08a-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U08a-precision.zip)

运行后检查 JSON 中的 `original[0].passed` 为真、`alternate.bad` 为 0，脚本退出码本身不能判定结果。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U08a` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![循环归约后的写回索引的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U08a.png)

</details>
