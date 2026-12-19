关联 Issue　#2012

带列偏移的 BF16 复制在 `MakeTensorDescOp` 处停止，XPU 后端无法把核内描述符转换为 LLVM 操作。即使单独补齐该转换，Bias + GELU 仍会用提升后的 FP32 寄存器访问 BF16 全局内存，导致类型校验失败。

## 修改内容

- `LoadStoreOpToLLVM.cpp` 将核内描述符转换为全局内存基址，复制操作继续单独传递形状、步幅和偏移。
- `TritonToTritonXPUPass.cpp` 在类型提升前通过私有本地内存暂存连续二维 BF16 块。仅在 KL3 TLE 路径能证明无掩码且基址和行距均满足 16 字节对齐等条件时启用，其他访问保留原指针路径。

与 #2042 在同一转换入口添加逻辑。这里的 BF16 暂存只在 KL3 的 TLE 路径开启。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `f97e7b740`](https://github.com/f-zhaoweiming/FlagTree/commit/f97e7b7407941b6652387d6a55c1d235ce36a091)。

- 仅增加描述符转换后，离线复制编译从 0/1 改善到 1/1，暂存编译仍为 1/4。
- 两处改动合用后，暂存编译 4/4，主机边界检查 11/11。实卡 BF16 复制 1/1，暂存从 2/8 提升到 8/8。
- 另用 FP16 和 FP32 检查核内描述符复制，实卡 2/2。

Bias + GELU 的暂存测试仅覆盖 BF16，另外两种精度只验证描述符复制。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 11/11 通过。主机 16/16 通过。

## 复现方法

[U13-U14-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U13-U14-repro.zip) · [U13-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U13-precision.zip)

在解压根目录使用同一份 XPU 构建，分别为两个子目录建立独立缓存。

```bash
(cd U13 && export TRITON_CACHE_DIR="$(mktemp -d)" && python3 repro.py)
(cd U14 && export TRITON_CACHE_DIR="$(mktemp -d)" && python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py)
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U13` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![核内描述符与 BF16 暂存的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U13.png)

</details>
