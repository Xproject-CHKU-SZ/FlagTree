**性能需求。** 对 2048×2048 个 FP32 元素计算 sigmoid，编译内核与同卡 Torch eager 的输出完全一致。预热后交错执行 16 组，设备中位数分别为 112.05 µs 和 74.93 µs。希望缩小这类独立激活内核与 eager 的耗时差距。

本例每块处理 8192 个元素，禁用 SDNN。中间代码已识别向量 sigmoid，LLVM 中仍可见逐元素的指数与除法。整条路径的耗时差已经复现，各条指令的独立成本仍需分开测量。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/device/trigonometric.xpu#L1267)

```mermaid
flowchart TD
    A["419 万个相同 FP32 输入"] --> B["Triton，每块 8192 个元素"]
    B --> C["设备中位数 112.05 µs"]
    A --> D["Torch eager，同卡同输入"]
    D --> E["设备中位数 74.93 µs"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U19-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python repro.py
```

两列分别为 Triton 和 Torch eager。计时使用设备事件，相同输入，两条路径的执行顺序交替。

| 指标 | Triton | Torch eager |
|---|---|---|
| 16 组设备计时的中位数 | 112.05 µs | 74.93 µs |
| 两路输出的最大绝对差 | 0 | 0 |

## 后续定位

另一次含 JIT 的配对试验中，连续 FP32 路径采用双缓冲后，单次调用中位数从 91.21 降至 65.49 µs，同轮 eager 为 60.15 µs。该组使用另一种调用和同步方式，需在同一组内比较。
