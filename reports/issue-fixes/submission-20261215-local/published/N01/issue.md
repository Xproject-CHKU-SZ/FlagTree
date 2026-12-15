**性能问题。** 在同一张 P800 上，减少寄存器间的数据搬运后，FP32 `softmax(x + bias)` 的耗时中位数降低 **38.0%**，仍比 eager 慢 **49.5%**。

| 2048 × 2048 | 融合核内 `vextracti.f` 静态条数 | 单次调用中位数 |
|---|---:|---:|
| 主干 | 1,138 | 186.64 µs |
| #1646 | 2 | 115.66 µs |
| 同轮 eager | — | 77.34 µs |

**定位**　只计算 `exp(x)` 和 `exp(−x)` 就能复现。编译器处理[向量指数](https://github.com/flagos-ai/FlagTree/blob/6380a8882c7baf29e932801a9e908a67c31c53d0/third_party/xpu/lib/Conversion/TritonXPUToLLVM/VectorizedOpToLLVM.cpp#L1355)时，先从向量寄存器逐个取出 16 个 FP32 值，再执行标量指数指令。

**修复**　#1646 通过每个核心私有的片上内存成组搬运 16 个值，保留逐元素指数计算。两版均通过 5 项数值检查。

[复现脚本](https://raw.githubusercontent.com/f-zhaoweiming/FlagTree/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1645/repro_vector_exp.zip) · [指令与数值检查](https://github.com/f-zhaoweiming/FlagTree/blob/3fb6727d59432937ecb95cca524222db3b4947e6/third_party/xpu/python/test/unit/language/test_grouped_exp.py#L51) · [早期实测图](https://github.com/f-zhaoweiming/FlagTree/blob/6bafc772e0daee62e1cf27597c36bd6523c22acd/review-evidence/issue-1645/p800-results.png)
