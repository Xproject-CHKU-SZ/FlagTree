**性能与数值问题。** 在 P800 上用公开的 FP32 `libdevice.exp2` 计算 SiLU，4,194,304 个元素的内核耗时中位数为 15.582 ms。只替换设备库中的实现后降到 0.797 ms。另有一个直接可见的错误，`exp2(128.0f)` 应返回正无穷，官方实现返回 0。

常见输入进入 FP64 范围缩减、32 项查表和多项式路径，KL3 为此执行软件双精度运算。正溢出分支也返回了错误的常量。可在正常范围用 FP32 多项式和精确的二进制缩放，并单独处理正溢出。内建 `tl.exp2` 的底数问题已有官方 #1248，本例使用的是公开设备库入口。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/device/trigonometric.xpu#L1509)

```mermaid
flowchart TD
    A["公开 FP32 exp2 的正常输入与正溢出输入"] --> B["正常输入走软件 FP64，正溢出返回 0"]
    B --> C["SiLU 15.582 ms，溢出分类错误"]
    A --> D["正常区用 FP32 FMA，正溢出返回正无穷"]
    D --> E["SiLU 0.797 ms，分类错误降到 0"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U24-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_public_exp2.py
```

计时在同一进程、同一流交错执行 20 组，输入相同，只切换 cluster bitcode，20 组均加快。exp2 参考为同操作数 CPU FP64 计算后转回 FP32，NaN 与无穷按分类核对。附件中的 `test_silu_same_process.py` 可用两份独立构建的 bitcode 重放计时。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| SiLU 设备中位数，20 对 | 15.582 ms | 0.797 ms |
| 相对同卡 eager SiLU 的最大绝对差 | 4.7684e-7 | 4.7684e-7 |
| 589,848 个 exp2 输入的分类错误数 | 9,218 | 0 |
| 有限值的最大 FP32 ULP 差 | 1 | 1 |

计时前将 `FLAG_FILL_BASE_BC` 和 `FLAG_FILL_CANDIDATE_BC` 分别设为官方与候选 cluster bitcode 的路径，`FLAG_FILL_RESULT` 设为新的结果 JSON 路径。

```bash
python -m pytest -q test_silu_same_process.py
```

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，SiLU 中位数 15.576 ms，589,848 项中分类错误 9,218 个。应用候选改动后，中位数 0.796 ms，20/20 对更快，分类错误归零。
