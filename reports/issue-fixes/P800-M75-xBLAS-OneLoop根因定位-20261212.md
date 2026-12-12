# M75 根因定位 · P800 批量矩阵乘

2026-12-12 · 五参 JIT 适配已通过实卡复测，原版 SDK 待厂商修复

**xBLAS 的 Algo 2 单循环批量矩阵乘中，设备模板声明和 JIT 生成的显式实例化不同步。** 模板定义要求六个函数形参，生成的 JL1 实例化只列了前五个，遗漏末尾的 `OneLoop loop_axis`。编译器找不到对应的函数模板，失败发生在生成该内核的设备代码之前。

```mermaid
flowchart LR
 A[原生 torch.bmm] --> A1[XMLIRC 和 xblasLtMatmul] --> B{本次选择的实现}
 B -->|命中出错路径| C[xBLAS Algo 2 单循环 JIT]
 C --> D[定义含 OneLoop 共六参]
 C --> E[显式实例化只有五参]
 D --> F[签名无法匹配]
 E --> F
 F --> G[编译退出]
 B -->|其他对照| H[完成矩阵乘]
```

[验证摘要](../../work/2026-12-12/m75-bmm-jit/verified.json) · [两种精度的原始签名与符号](../../work/2026-12-12/m75-bmm-jit/signatures.json) · [纯 Torch 复现程序](../../work/2026-12-12/m75-bmm-jit/cases.py) · [离线重放结果](../../work/2026-12-12/m75-bmm-jit/replay.json) · [最小 C++ 用例](../../work/2026-12-12/m75-bmm-jit/minimal.cc)

## 证据链

1. 个人容器的 PyTorch 2.9.0+cu129 直接对三维张量调用 `torch.bmm`。调用前观测到 Triton 和 F06 均未加载。每例独立进程，将本次编译的临时源码留存并核验 SHA-256。FP32 的 4,097 列转置和连续两种布局，以及 512 列历史几何，生成的失败源码逐字节相同。FP16 使用另一种参数类型特化，遗漏相同。
2. 生成文件共 69,989 行。行标记指向 `xBLAS/src/device/kunlun3cpp/bmm/algo_2/bmm_one_loop.h`。生成文件 69850–69856 行为定义，69982–69988 行为显式实例化。这里的行号指向拼接后的 `0.xpu`，不等同于厂商仓库源码行。生成文件 57381 行将 `OneLoop` 定义成枚举类，M、N、K 分别对应 0、1、2。内核体第 69886、69896、69908、69917、69935、69942 行用这一参数读取分块循环次数并设置分块索引，不能随意删除或固定为某一轴。
3. 两种精度的独立进程都记录到这一调用链：`at::_ops::bmm::call → redispatch → _XMLIRC → libxpu_blas.so!xblasLtMatmul → libxpujitc.so`。两次取回的 JIT 源码与未启用记录的对照逐字节一致。栈中 xBLAS 内部若干函数没有公开符号。 [FP32 调用栈](../../work/2026-12-12/m75-bmm-jit/callers/qk_4097.log.zst) · [FP16 调用栈](../../work/2026-12-12/m75-bmm-jit/callers/pv_512_historic_half.log.zst) · [栈摘要](../../work/2026-12-12/m75-bmm-jit/frames.json)。容器未允许调试器跟踪，未启动的调试器用例排除。实际记录由测试程序自己的标准退出回调完成。
4. 已加载库指纹见 [组件校验](../../work/2026-12-12/m75-bmm-jit/vendor-identities.json)。随包 XHPC 清单标记 XBLAS 为 `ba2bff584e8cbcd6ad7f15f32e921102f5e0323b`，XTDK 为 3.6.27.1。实际加载的 libxpujitc.so 与 xBLAS 依赖目录中的副本 SHA-256 相同。xBLAS 和 DNN 均含相同的设备模板正文，不能仅凭一个字符串判定调用者。

## 改一处后的离线对照

在同一份捕获文件中只改变最后一个形参。使用容器内的 XPU Clang 4.0.0（基于 LLVM 19.1.7）以设备模式 `--xpu-device-only --xpu-arch=xpu3 -std=c++17 -O2` 编译。这是独立的设备工具链，跟运行时 JIT 分别取证。未覆盖厂商文件，未向 P800 传入实验目标文件。

| 生成文件的函数形参 | FP32 QK | FP16 概率乘 V | 结论 |
|---|---|---|---|
| 原五参 | 显式实例化失败 | 显式实例化失败 | 同类错误复现 |
| 末尾补 `int` | 失败 | 失败 | 仅参数个数一致仍不够 |
| 末尾补 `OneLoop loop_axis` | 生成 23,720 字节目标文件 | 生成 23,772 字节目标文件 | LLVM IR 与设备 ELF 的符号均包含正确枚举 |

[FP32 单行差分](../../work/2026-12-12/m75-bmm-jit/qk_4097.diff) · [FP16 单行差分](../../work/2026-12-12/m75-bmm-jit/pv_512_historic_half.diff) · [离线编译程序](../../work/2026-12-12/m75-bmm-jit/replay.py) · [不依赖 SDK 的 GCC 对照](../../work/2026-12-12/m75-bmm-jit/minimal.json)

## 形状和布局对照

下表的 B 为批矩阵数，M、N、K 为输出行数、输出列数和归约维。成功表示原生调用同步完成，未据此推断其内部实现。历史复现将四个头折入批维，保留矩阵几何。输入是定种子合成数据。

| 独立进程 | 类型 | B | M × N × K | 右矩阵步幅 | 实际结果 |
|---|---|---:|---|---|---|
| [qk_4097](../../work/2026-12-12/m75-bmm-jit/original/qk_4097.json) | FP32 | 4 | 17 × 4097 × 16 | 65552, 1, 16 | [五参失败](../../work/2026-12-12/m75-bmm-jit/original/qk_4097.log.zst) |
| [pv_4097](../../work/2026-12-12/m75-bmm-jit/original/pv_4097.json) | FP32 | 4 | 17 × 16 × 4097 | 65552, 16, 1 | [执行成功](../../work/2026-12-12/m75-bmm-jit/original/pv_4097.log.zst) |
| [qk_2048](../../work/2026-12-12/m75-bmm-jit/original/qk_2048.json) | FP32 | 4 | 17 × 2048 × 16 | 32768, 1, 16 | [执行成功](../../work/2026-12-12/m75-bmm-jit/original/qk_2048.log.zst) |
| [qk_4097_dense](../../work/2026-12-12/m75-bmm-jit/original/qk_4097_dense.json) | FP32 | 4 | 17 × 4097 × 16 | 65552, 4097, 1 | [五参失败](../../work/2026-12-12/m75-bmm-jit/original/qk_4097_dense.log.zst) |
| [qk_4097_single](../../work/2026-12-12/m75-bmm-jit/original/qk_4097_single.json) | FP32 | 1 | 17 × 4097 × 16 | 65552, 1, 16 | [执行成功](../../work/2026-12-12/m75-bmm-jit/original/qk_4097_single.log.zst) |
| [qk_512_historic](../../work/2026-12-12/m75-bmm-jit/original/qk_512_historic.json) | FP32 | 4 | 512 × 512 × 64 | 32768, 1, 64 | [五参失败](../../work/2026-12-12/m75-bmm-jit/original/qk_512_historic.log.zst) |
| [pv_512_historic_half](../../work/2026-12-12/m75-bmm-jit/original/pv_512_historic_half.json) | FP16 | 4 | 512 × 64 × 512 | 32768, 64, 1 | [五参失败](../../work/2026-12-12/m75-bmm-jit/original/pv_512_historic_half.log.zst) |
| [qk_4096](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4096.json) | FP32 | 4 | 17 × 4096 × 16 | 65536, 1, 16 | [五参失败](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4096.log.zst) |
| [qk_4095](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4095.json) | FP32 | 4 | 17 × 4095 × 16 | 65520, 1, 16 | [五参失败](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4095.log.zst) |
| [qk_4097_double](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4097_double.json) | FP32 | 2 | 17 × 4097 × 16 | 65552, 1, 16 | [五参失败](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_4097_double.log.zst) |
| [qk_2049](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_2049.json) | FP32 | 4 | 17 × 2049 × 16 | 32784, 1, 16 | [执行成功](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_2049.log.zst) |
| [qk_8193](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_8193.json) | FP32 | 4 | 17 × 8193 × 16 | 131088, 1, 16 | [五参失败](../../work/2026-12-12/m75-bmm-jit/dispatch/qk_8193.log.zst) |
| [pv_8193](../../work/2026-12-12/m75-bmm-jit/dispatch/pv_8193.json) | FP32 | 4 | 17 × 16 × 8193 | 131088, 16, 1 | [五参失败](../../work/2026-12-12/m75-bmm-jit/dispatch/pv_8193.log.zst) |

形状和步幅能影响库的实现选择。4,097 列的转置与连续右矩阵均报错，批矩阵数改为 1 后可执行。相同长度下的概率乘 V 在这组几何上也可执行。4,095、4,096、4,097 三个相邻宽度均失败，2,048 与 2,049 均可执行。原 512 列例子仍可命中同一问题。不能由单个长度、奇偶性或连续性推导出普遍的拒绝规则。

## 修复位置与验收边界

**发射核对改变了最初的修补建议。** 上述离线对照说明六参显式实例化能编译。真实发射中，前五个结构体合计 468 字节，收到的 472 字节参数块末尾分别出现 0、64、42、9、0，与五个用例的实际循环轴均不相符。这五组六参对照均在发射前停止。首个参数内已有 `_one_loop_axis` 字段，两个特化均位于字节偏移 140，M、N、K 与分块数逐项对应。

在生成源码提交给 xpurtc 时保留五参，改为读取 `mm_args_base.one_loop_axis()`。原生库冷启动 9 组失败、4 组成功。使用限定源码摘要的进程内适配器后，13 组均通过，原失败的 9 组均与同精度逐头二维矩阵乘一致。4097 和 8193 列的 6 个注意力子图及 512 列 FP16、FP32 的 QK、PV 也已实测。该方案未修改已安装的 SDK。厂商原版待修，整模得分未改。

[本地使用与回执](p800-sdk/M75/README.md) · [Issue](p800-sdk/M75/ISSUE.md) · [PR](p800-sdk/M75/PR.md) · [已验证的生成源码差分](p800-sdk/M75/oneloop.diff) · [早期逐头对照](P800-F06-行缓冲与流式Softmax复测-20261212.md)
