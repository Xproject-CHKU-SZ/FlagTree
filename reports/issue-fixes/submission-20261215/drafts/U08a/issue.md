**编译正确性缺陷。** 对 512×1024 输入按 8×128 的块计算在线 Softmax 分母，重放同一份输入中间代码，`CoreTiling` 首先在 `tt.addptr` 报 `requires the same encoding for all operands`，编译无法继续。

循环状态参与地址计算时，操作数的布局没有一致传播。把每行状态保留为二维可以绕过这个触发点，512 个分母全部在容差内。编译器修复还需要覆盖原写法中参与地址计算的全部操作数。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/lib/Dialect/TritonXPU/Transforms/CoreTiling.cpp)

```mermaid
flowchart TD
    A["同一份在线 Softmax 中间代码"] --> B["一维循环状态进入 CoreTiling"]
    B --> C["tt.addptr 操作数布局不同"]
    A --> D["调用方把每行状态保留为二维"]
    D --> E["512 个行分母通过数值核对"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U08a-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

两列分别为原循环状态与二维状态绕行。附件内 `core.mlir` 和 `mlir_witness.py` 可重放首个错误。二维写法的通过结果可用于定位布局传播。

| 用例 | 原写法 | 二维状态绕行 |
|---|---|---|
| 同一份输入中间代码 | tt.addptr 布局不一致 | 512 个分母零超差 |

## 后续定位

后续本地对照从输出指针追踪行索引，原始 IR 通过 CoreTiling，重建内核在 4、8、16 行分块下输出正确、保护位完整。只在 `tt.addptr` 前补布局转换仍会在 16 行时写错 345 项并改写 3 个保护位。
