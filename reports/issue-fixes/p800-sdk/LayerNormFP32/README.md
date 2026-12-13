# P800 FP32 LayerNorm 前向复现包

**2026-12-13 · 昆仑芯 P800 KL3**　[缺陷描述](ISSUE.md) · [修复建议与回归清单](PR.md) · [实测数据及设备代码指纹](evidence.json)

## 快速复现

在一张已分配的 P800 上进入解压目录。默认选择可见设备 0。先运行下列任一命令。原库会完成两个样本并返回 1，表示复现了数值失败。

```bash
python repro.py --backend sdk --json sdk-before.json
```

```bash
python repro.py --backend torch --json torch-before.json
```

两条命令使用同一组固定的 `[137,832]` FP32 张量。`raw` 是原始输入，`shifted` 是每行减去本行首元素的对照。原版的典型输出如下。

```text
offset_832 raw      y_bad=107742/113984  max_abs=1.352029800415039     rstd_bad=136
offset_832 shifted  y_bad=0/113984       max_abs=4.291534423828125e-06 rstd_bad=0
```

SDK 入口额外打印 `var[0]`、负方差行数和零方差行数。默认首行 `var[0]=0.001953125`，FP64 参考约为 `0.002552190566`。在本次 P800 原环境中已核对两条入口的全套结果。[SDK 回执](p800-sdk.json) · [PyTorch 回执](p800-torch.json)

## 环境与命令

| 模式 | 所需环境 | 行为 |
|---|---|---|
| `sdk` | Linux，Python 3.10，NumPy，C++17，配套 XDNN 头文件、XRE 和运行库 | 在临时目录编译 [sdk_probe.cc](sdk_probe.cc)，通过 XRE 传输张量和同步，调用 `api::layer_norm<float,float>` 两次，分别读方差和倒标准差。可独立于 PyTorch 运行 |
| `torch` | Linux，Python，NumPy，P800 XPyTorch，设备通过 `cuda` 兼容层暴露 | 核对 `torch.native_layer_norm` 三项输出及 `F.layer_norm` 的 y，检查输入字节一致性 |
| `replay` | CPU 与 NumPy，已验 NumPy 2.2.6 和 2.3.5 | 用 [replay.py](replay.py) 恢复旧版统计和仿射运算，逐项校验旧设备回执的张量 SHA-256 |

输入已固化于 `inputs.npz`，运行前校验摘要，使用 `allow_pickle=False`。所有用例离线执行。复现包仅含合成数据和诊断材料，厂商运行库由测试环境提供。若机器上有多个设备，可用 `--device` 选择已分配的逻辑卡号。

SDK 模式默认读取当前 Python 环境下的 `site-packages/torch_xmlir` 和 `$PREFIX/xcudart/lib/libxpurt.so.12.9.1.kunlun`。原 XMLIR 发行版需要同目录的 `libcudart.so.12.9.1.kunlun` 注册设备函数。脚本在文件存在时先加载该组件。可按以下方式明确指定路径，`--build-only` 仅做编译与加载检查。

```bash
python repro.py --backend sdk --sdk-root /path/to/torch_xmlir --xpurt /path/to/xcudart/lib/libxpurt.so.12.9.1.kunlun --build-only
```

`--sdk-root` 下使用 `libxpuapi.so`、`xhpc/xdnn/include/xpu/xdnn.h`、`xre/include/xpu/runtime.h`，也会搜索 `include` 和 `/usr/local/xpu/include`。已测编译器命令为 `c++`，可用 `CXX` 指定可执行文件。复测新库请在配套的新环境中启动独立进程，核对回执 `loaded_sha256` 的实际加载文件。

### 无设备时重放旧版

```bash
python repro.py --backend replay --suite all --json replay.json
```

旧版离线重放预期为 `old_bit_matches=16/16, accuracy_passed=8/16`。该模式退出码 0 表示所有重放字节均匹配旧回执。新库验收使用以下设备命令。

### 厂商交付后

```bash
python repro.py --backend sdk --suite all --json sdk-after.json
python repro.py --backend torch --suite all --json torch-after.json
```

设备模式返回 0 表示所选各组全部通过，1 表示数值检查未通过，2 表示环境、运行或输入校验异常。两条命令分别执行，并保留各自的 JSON。目标是两份均为 `accuracy_passed=16/16`。`old_bit_matches` 表示与旧版异常结果的相似性，修复后允许变化。

### 在 P800 上验证分块 Welford 原型

[独立设备内核](welford.xpu) 通过 [校验脚本](check_welford.py) 启动。此项额外依赖 XPyTorch 和带 `triton.experimental.tle.raw` 的 KL3 FlagTree 环境。复现实测使用 XPyTorch 2.9.0+cu129、Triton 3.6.0，`libtriton.so` 的 SHA-256 为 `84ff9ed867a1bb79193e0bc2b04f7f947b3caf5c5a8605416908601d5fd5d052`。只复现原库缺陷时运行上面的 `repro.py` 即可。

```bash
python check_welford.py --bench --json welford.json
```

去掉 `--bench` 可只跑精度。脚本使用 16 组固定输入和 24 组边界输入，分别检查 y、均值、总体方差和倒标准差。每组执行逐行写和批量写，检查逐位一致。`bad` 使用转回 FP32 的参考，`bad_fp64` 直接使用 FP64。已测结果为 40/40 组通过。计时模式会在每个列宽的独立进程中交错回放原生和两种原型的三输出图。每张图 32 次调用，21 轮，`timing.median_us` 为每次调用的中位数。[实机回执](p800-welford.json) · [与 F06 的逐位对照](fusion-check.json)

## 数据和口径

- 全套有 768、832、1,024、1,536 四种列宽，每组 137 行。`offset` 和 `tiny` 各有原始组与平移组。固定输入、向量权重、偏置均以 FP32 保存，原始输入为设备加法完成后的操作数。各入口的同一输入只计一次。
- 逐行按当前实际操作数用 FP64 计算总体方差、均值、倒标准差和仿射输出。参照值转回 FP32 后，以 `abs(actual − ref) > 0.0003 + 0.0003 × abs(ref)` 标记超差。全套均为有限测试输入，非有限值和应为正但返回非正的方差均判失败。`first_bad_flat_index` 为数值超差的首个零起始下标，方差正性另看 `lost_positive`。此口径用于单算子数值定位。
- 每组的 `matches_old` 对照历史同形状、同操作数的原始小端 FP32 字节。`evidence.json` 单列了此前独立中心化原型的 32 组数据和计时。`centered_stats.xpu.h` 保留两遍中心化对照的算法摘录。本次建议采用 `welford.xpu` 的分块实现。
- 对外压缩包根目录含报告和 `SHA256SUMS`，在解压目录运行 `sha256sum -c SHA256SUMS` 可检查包内所有交付文件。
