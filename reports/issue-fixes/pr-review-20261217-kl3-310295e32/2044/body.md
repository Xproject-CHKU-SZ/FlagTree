关联 Issue　#2043

带填充的 Softmax 输入按有效列数计算行首时，会从错误位置读取偏置。标量路径还可能把相邻列当成相邻行，写到目标窗口外。

## 修改内容

- 在 LoadStoreOpToLLVM.cpp 中按物理行距定位输入，按有效列数搬运，并将标量写回限制在相邻列。
- TileAnalysis.cpp 检查末维能否容纳整向量。该检查和 #1993 共用，完整的短行分工由 #1993 处理。
- 离线测试检查最后一次输入搬运到第一次输出搬运之间的实际写入，兼容逐列读取，并核对偏移、寄存器及行数。

## 验证结果

历史对照使用基线 `310295e32`。原补丁曾有 4 项 FP16 向量化编译失败。增加末维检查后，原草稿候选的 24 项行距测试已通过离线编译。

历史基线曾发生 NoC 超时。故障基线仅保留历史主机对照。实卡结果只覆盖整合版在所列形状上的表现，无法单独确认该超时的根因。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 48/48 通过。主机 6/6 通过。另有 24 项补测通过，包含重复覆盖时单独计数。

同一份窗口检查在首轮官方基线 `ca9d74b28` 上 0/6、整合版上 6/6。P800 上带填充行距 24/24、原地 Softmax 24/24，覆盖 FP16、BF16、FP32 的标量及向量路径。FP16 和 BF16 原地用例还用相同输入独立重算写回前的 FP32 值，核对舍入后与实际输出逐位一致。

## 复现方法

在整合版源码根目录先做窗口检查。通过后才在 P800 上运行行距测试。旧附件中的行窗口断言仅用于历史对照。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q third_party/xpu/python/test/unit/language/test_row_window.py
python3 -m pytest -q third_party/xpu/python/test/unit/language/test_pitched_row_softmax.py
```

**离线复现材料**　[M124-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/repro/M124-repro.zip) · [分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/results.csv) · [文件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/SHA256SUMS)

<details>
<summary>历史基线与原补丁的验证截图</summary>

![M124 回归结果](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/a4ccd79db119e4e70bcd565db99d9f82cda33e74/kl3-m124-d03-310295e32/screenshots/M124.png)

</details>
