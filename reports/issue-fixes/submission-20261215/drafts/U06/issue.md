**数值正确性问题。** 相同 FP32 输入、权重和偏置，在 P800 上运行多行仿射 LayerNorm。SDNN 路径与同卡 eager FP32 的最大绝对差为 11.80043，cluster 路径为 1.90735×10⁻⁶。

只切换后端即可重现差异。后续对齐中间操作数时发现，归约输出和逐行运算使用的行距不同。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/backend/compiler.py)

```mermaid
flowchart TD
    A["同一组输入和仿射参数"] --> B["SDNN 执行路径"]
    B --> C["对照 eager FP32 最大差 11.80043"]
    A --> D["cluster 执行路径"]
    D --> E["最大差 1.90735e-6"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U06-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

两列分别为 SDNN 与 cluster。附件同时运行两条后端并保存结果。

| 指标 | SDNN | Cluster |
|---|---|---|
| 对照同卡 eager FP32 的最大绝对差 | 11.80043 | 1.90735e-6 |

## 后续定位

相同输入的后续对照表明，归约结果按行紧密存放，部分消费者却按每行 32 个 FP32 值访问。调整布局并逐行取分母后，原例最大绝对差降至 1.91×10⁻⁶。独立修正对单行和乘倒数变体仍有限制。随后本地累计构建通过了 36 组原式与变体以及 34 组宽度检查。含 BF16 源平方的四组结果仍与先升精度再平方有差异。
