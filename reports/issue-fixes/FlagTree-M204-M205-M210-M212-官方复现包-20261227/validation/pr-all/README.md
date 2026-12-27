# 四个 PR 补丁联合应用复验

北京时间 2026-12-27。本报告回答“把四个 PR 一起用上是否仍能修复有效”。

```mermaid
flowchart LR
 A["官方纯净 main 4cb78fda4"] --> B["同时应用 M204 + M205 + M210 + M212 补丁<br/>无冲突，tree b8e6069d78f4"]
 B --> C["联合库 libtriton 826765d9d9a4<br/>compiler.py 71aaddd2a926"]
 C --> D["M210：16 模块并发 64/64<br/>2 个锁测试通过"]
 C --> E["108 个 AOT 核全部编译<br/>M204 10 / M205 2 / M212 96"]
 E --> F["P800：15 个扩展用例全部<br/>rc=0 bad=0 max_abs=0"]
```

## 联合构建

- 基线仍为官方纯净 `4cb78fda4`。将交付包四个补丁一次性应用到同一源码树，`build.py` 的 Git cache/index 应用无冲突；变更仅涉及 5 个生产文件和 4 个新增测试文件。
- 联合源码树 `b8e6069d78f4f22675412d1765ec5a058ab14c64`，组合补丁 SHA-256 `a53db4f6dba5993e6c71f9207b6f9adac088ac1280bfc22a2b1bb807c080bf6e`。
- 联合库 `libtriton.so` SHA-256 `826765d9d9a4a47ff1218cc61f7eb4a753ce60e69f81320f5f70596b6f473fb8`；`compiler.py` SHA-256 `71aaddd2a926566ab030dd320e4c077e862489d6a78582abaef950204637df68`。
- 对最初的三个 AOT 缩减核，联合库生成的镜像与各自单补丁库逐字节一致：M204 `df1e6fbce0ae…`、M205 `6d3f43f728a8…`、M212 `56f671e9a081…`。M204 全部 10 个编译变体、M205 2 个变体及 M212 六种 `BLOCK` 的唯一镜像也与各自单补丁构建逐一相同，说明补丁组合没有改变目标代码生成。

## M210 联合库复验

沿用同一 16 份 SDNN MLIR 与四线程屏障驱动，结果见 [m210/summary.json](m210/summary.json)：16/16 串行成功，四线程 `64/64` 镜像与串行一致，`races=0`、`unknown=0`。逐模块记录中的 `lib` 均为 `826765d9d9a4…`、`compiler` 均为 `71aaddd2a926…`。联合库上的两个锁边界单测为 `2 passed in 0.94s`。

## P800 扩展矩阵

联合库先编译 108 个 AOT 核（M204 10、M205 2、M212 96），全部成功且镜像/元数据自洽。M212 的宽度是运行时参数，16 种宽度在每个 `BLOCK` 下均归并为同一个二进制，因此 96 个变体只产生 6 个唯一 `xpubin`；设备上对 `BLOCK=16/32/64/128/256/512` 各运行一次运行时宽度 129，覆盖“多个完整块＋尾块”及“单块不足”两类边界。其余 90 个宽度变体本次完成编译核验，未逐项上卡。

| 用例 | 联合库 xpubin SHA-256 | rc | bad | max_abs | 健康 |
| --- | --- | ---: | ---: | ---: | --- |
| M204-w122-fp32-cut7-default | `297e36173421…` | 0 | 0 | 0.0 | true |
| M204-w195-fp16-cut0-default | `143afdfa1fd0…` | 0 | 0 | 0.0 | true |
| M204-w195-fp16-cut7-default | `a288a5a5eaa9…` | 0 | 0 | 0.0 | true |
| M204-w195-fp32-cut0-cap1024 | `f6bbda97ea33…` | 0 | 0 | 0.0 | true |
| M204-w195-fp32-cut7-cap1024 | `f54bf216a27b…` | 0 | 0 | 0.0 | true |
| M204-w77-fp32-cut0-default | `df1e6fbce0ae…` | 0 | 0 | 0.0 | true |
| M204-w77-fp32-cut7-default | `30775df39da7…` | 0 | 0 | 0.0 | true |
| M205-w15 | `6d3f43f728a8…` | 0 | 0 | 0.0 | true |
| M205-w29 | `447936faed9d…` | 0 | 0 | 0.0 | true |
| M212-w129-b128 | `56f671e9a081…` | 0 | 0 | 0.0 | true |
| M212-w129-b16 | `bd3c66740dab…` | 0 | 0 | 0.0 | true |
| M212-w129-b256 | `5d6c5fb3541d…` | 0 | 0 | 0.0 | true |
| M212-w129-b32 | `2ecdf863edde…` | 0 | 0 | 0.0 | true |
| M212-w129-b512 | `26389447c0cc…` | 0 | 0 | 0.0 | true |
| M212-w129-b64 | `43d9caf9a8f0…` | 0 | 0 | 0.0 | true |

15 项均满足 `rc=0`、`bad=0`、`max_abs=0.0`、`healthy=true`、`actual==reference`；前 128 与后 128 元素保护区及输入未改写，前后原生自检通过，驱动事件无异常标记。逐项摘要见 [results.csv](results.csv) 与 [results.json](results.json)，原始关键回执在 [device-receipts](device-receipts)。

## 范围

- 这是算子与编译器层面的联合复验，未重新跑完整模型评测，因此不能替代整模得分验收。
- M204 设备执行 7 个高风险变体，覆盖 FP32/FP16、宽度 77/122/195、cut0/cut7 以及原 `buffer_size_limit=1024` 选项；另外 3 个变体（宽度 122 cut0 与宽度 195 FP32 默认路径两项）已编译通过且与单补丁镜像相同，未单独上卡。
- M205 两个宽度变体均已上卡。M212 六种唯一分块镜像均已上卡。M230 仍不属于官方库缺陷。
