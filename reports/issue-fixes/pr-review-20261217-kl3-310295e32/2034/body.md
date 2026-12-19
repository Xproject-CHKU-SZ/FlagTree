关联 Issue　#2011

P800 的 PyTorch CUDA 兼容层向 Inductor 报告 SM86。XPU 后端直接使用架构号 86，导致 LLVM 查找不存在的 `xpu86` 目标，内核无法编译。

## 修改内容

- 在 `compiler.py` 的 `XPUBackend` 初始化时，仅对 `GPUTarget("cuda", 86, 32)` 检查 PyTorch 设备可用性及当前驱动类型。
- 仅当活动驱动是 `XPUDriver`，且实际目标满足 `arch=3`、`warp_size=1` 时使用该目标。其他输入和未命中条件的请求保留原始目标。

## 验证结果

2026 年 12 月 16 日在 P800 KL3 上验证，使用 XPU Release 和 Python 3.10。对照基线 [`310295e32`](https://github.com/flagos-ai/FlagTree/commit/310295e328731443f3d56b6ee30ee1def30ec34b)，修复结果对应[已测提交 `8431bacb6`](https://github.com/f-zhaoweiming/FlagTree/commit/8431bacb6532f63d798a05262a6ea266c177fd14)。

- 基线在兼容入口解析出 `arch=86` 并编译失败。修复后，兼容入口和驱动原生入口均解析为 `arch=3`，两次发射对 1 至 33 求和均得到 561。
- 补测 FP16 和 BF16 输入分别走两种入口，FP32 写回结果 4/4 通过。

实测仅覆盖活动 KL3 设备上的两种目标入口，其他架构号未做兼容映射。

## 26 份草稿的整合复测

在官方 [`2f003bd86`](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 上整合本批修改。P800 KL3 实际加载交付树 `b07735ed2165` 的 XPU Release，使用 Python 3.10、9 月版 XPyTorch，启动前设置 `FLAGTREE_BACKEND=xpu` 与 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。本项主计划 5/5 通过。主机 2/2 通过。另有 4 项补测通过，包含重复覆盖时单独计数。

## 复现方法

[U12-repro.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U12-repro.zip) · [U12-precision.zip](https://github.com/f-zhaoweiming/FlagTree/raw/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/repro/U12-precision.zip)

在当前驱动为 KL3 的环境中运行，核对两条 JSON 记录的 `resolved` 均指向架构 3、`sum` 均为 561，避免把脚本正常退出当作编译成功。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 repro.py
```

[分项结果](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/results.csv)（筛选 `U12` 组） · [附件校验值](https://github.com/f-zhaoweiming/FlagTree/blob/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/SHA256SUMS)

<details>
<summary>查看验证截图</summary>

![SM86 兼容目标解析的验证记录](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/abd0666303a6012e02b741a6f25fb61907182216/kl3-validation-310295e32/screenshots/U12.png)

</details>
