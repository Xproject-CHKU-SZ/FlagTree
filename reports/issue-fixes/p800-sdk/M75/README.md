# M75 · 无宿主源码时的 P800 验证办法

[Issue 审阅稿](ISSUE.md) · [PR 审阅稿](PR.md) · [生成文件差分](oneloop.diff) · [完整定位记录](../../P800-M75-xBLAS-OneLoop根因定位-20261212.md)

**结论**　保留五个发射参数，在提交给 JIT 的源码中用 `const OneLoop loop_axis = mm_args_base.one_loop_axis();` 取得循环轴。对应源文件由 xBLAS 在运行时生成。已测 SDK 的宿主没有可靠传递第六个轴值。仅给显式实例化多写一个参数会掩盖这个问题。

| 方式 | 用途 | 限制 |
|---|---|---|
| `original` | 原版冷启动对照 | 已知问题会直接退出，单独运行 |
| `repair` | 本次测试进程在提交源码时完成修补，继续执行原生 BMM | 仅限已核对的两份 SDK 二进制、两种源码 SHA-256 和本目录列出的单卡测试 |
| `headwise` | 每个头调用一次二维 mm 后按批维堆叠 | 可独立核对结果，计时包含分头及堆叠 |

## 运行

在已分配的一张空闲 P800 环境中，从 FlagTree 根目录分别启动以下命令。不要在同一 Python 解释器内切换模式。默认模式为原版。

```bash
python reports/issue-fixes/p800-sdk/M75/repro.py qk_4097 --mode repair
python reports/issue-fixes/p800-sdk/M75/repro.py pv_512_historic_half --mode repair
python reports/issue-fixes/p800-sdk/M75/repro.py pv_8193 --mode repair
python reports/issue-fixes/p800-sdk/M75/repro.py qk_4097 --mode headwise
```

最后一行 JSON 给出 `status`、数值误差、输入与重复执行检查。修补成功时标准错误中有 `M75 JIT` 的修补前后摘要，以及 `M75 launch` 的分块及轴信息。原本就成功的对照不会打印修补记录。脚本只使用定种子合成张量。退出后不会改动系统路径、厂商库或 FlagTree 默认执行路径。

## 作用范围

- [repro.py](repro.py) 在导入 Torch 前校验两个动态库的 SHA-256，在加载后复核实际路径。修补模式依赖本次 Linux x86-64、Python 3.10、g++、libcrypto 和已验证的 xpurtc C++ 调用约定。SDK 不匹配时停止，避免在未知二进制上使用此适配器。
- [adapter.cc](adapter.cc) 仅供独立测试。它在本进程临时接收提交给 xpurtc 的源码，精确匹配原始摘要并校验新摘要。检查首次对应发射的参数长度和内嵌轴，只读核对分块。没有修改发射参数、向进程外注入代码或安装全局加载器。只支持本次单线程复测方式。缓存复用、并发及其他 SDK 构建需厂商另验。
- 首轮发现 xBLAS 会使用自己的磁盘缓存，常规临时目录隔离并不覆盖它。已将首轮生成的两个条目按修改时间、特化和校验值移入本次测试的证据目录。正式对照禁用 xBLAS 磁盘缓存并配置独立路径，重新确认原版九组编译错误。
- 整模默认路径保持不变。需要无适配器的通用诊断时，可调用 `repro.headwise(a, b)`，输入须为批数相同、形状适合 BMM 的三维张量。不要把逐头路径的时间当成原生 BMM 性能。

## 验证记录

| 证据 | 本地记录 |
|---|---|
| 独立 BMM | [13 组汇总及指纹](../../../../work/2026-12-12/m75-bmm-jit/source-fix/verified.json) · [原版](../../../../work/2026-12-12/m75-bmm-jit/source-fix/complete/original.json) · [修补版](../../../../work/2026-12-12/m75-bmm-jit/source-fix/complete/repair.json) |
| 轴的来源 | [结构体布局](../../../../work/2026-12-12/m75-bmm-jit/source-fix/fields.log.zst) · [六参发射前停止](../../../../work/2026-12-12/m75-bmm-jit/source-fix/cached/sizes.log.zst) · [五参实际执行](../../../../work/2026-12-12/m75-bmm-jit/source-fix/complete/repair.log.zst) |
| FP16 舍入及联测 | [512 列及舍入区间](../../../../work/2026-12-12/f06-limit-audit/scalar-row/combined/plus_precision.json) · [长序列注意力](../../../../work/2026-12-12/f06-limit-audit/scalar-row/combined/plus_integrated.json) · [单列广播](../../../../work/2026-12-12/f06-limit-audit/scalar-row/README.md) |
| 回归材料 | [独立验证程序](../../../../work/2026-12-12/m75-bmm-jit/source-fix/verify.py) · [缓存隔离回执](../../../../work/2026-12-12/m75-bmm-jit/source-fix/preserve.log.zst) |

本目录未包含厂商完整生成文件或二进制。Issue 和 PR 已在本地整理，厂商仓库和线上提交地址均未提供。
