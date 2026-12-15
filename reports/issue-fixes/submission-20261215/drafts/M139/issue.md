**性能问题。** 单精度标量误差函数 `erf` 的倒数表达式用了未带 `f` 后缀的常量，编译器因而产生双精度除法。P800/KL3 会调用软件除法辅助函数。对 65,536 个相同输入，只把相关算术保持为 FP32 并保留带符号零后，设备耗时中位数从 324.75 µs 降到 278.61 µs。

`erf` 用于 GELU 等计算。这里的输入和返回值都是 FP32，倒数表达式的双精度提升增加了设备执行成本。原近似式还会丢失负零的符号，可在计算前直接返回零输入。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/device/trigonometric.xpu#L1616)

```mermaid
flowchart TD
    A["标量 FP32 erf 输入"] --> B["倒数式中的常量把运算提升为 FP64"]
    B --> C["调用软件双精度除法"]
    A --> D["常量加 f 后缀，零输入直接返回"]
    D --> E["65,536 个输入从 324.75 降到 278.61 µs"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `M139-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_scalar_erf.py
```

同一内核、同一批操作数，在同一卡上交错运行 20 对，只替换 cluster bitcode，补丁在 20 对中都更快。边界测试遍历所有 FP16 位型提升到 FP32，并额外检查带符号零、无穷和 NaN。绝对误差门槛为 6e−7。计时重放入口为 `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 标量 erf 设备中位数，20 对 | 324.75 µs | 278.61 µs |
| 相对 CPU FP64 的最大绝对差 | 3.0282e-7 | 4.4880e-7 |
| 特殊值和带符号零回归 | 1 项失败 | 1 项通过 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，中位数 317.49 µs，负零变为正零。应用候选改动后，中位数 271.00 µs，20/20 对更快，保留负零。
