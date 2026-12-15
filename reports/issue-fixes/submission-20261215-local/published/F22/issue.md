**在线 Softmax 编译中止。** 输入 IR 验证通过，分配共享内存时却触发 `expected the same element type` 断言。

**定位**　[BroadcastOp::fold](https://github.com/flagos-ai/FlagTree/blob/6380a8882c7baf29e932801a9e908a67c31c53d0/third_party/xpu/lib/Dialect/TritonXPU/IR/Ops.cpp#L307-L319) 把 `f32` 常量广播到元素为 `vector<16xf32>` 的张量。MLIR 的 `resizeSplat` 只允许改变形状，要求两端元素类型一致。

**修复**　#1641 在调用前检查元素类型。原始和缩减用例均通过分配后的 IR 验证。

| 元素类型 | 折叠行为 |
|---|---|
| 相同 | 沿用 `resizeSplat` |
| 不同 | 保留广播，由后续阶段处理 |

**复现**　将 [11 行 IR](https://github.com/f-zhaoweiming/FlagTree/blob/61e442f44ffb1acba334c0753497f14286d2454e/third_party/xpu/python/test/unit/backends/broadcast_splat_fold.mlir) 和 [测试脚本](https://github.com/f-zhaoweiming/FlagTree/blob/61e442f44ffb1acba334c0753497f14286d2454e/third_party/xpu/python/test/unit/backends/test_broadcast_splat_fold.py) 放在同一目录，用 XPU 构建运行 `python -m pytest -q test_broadcast_splat_fold.py`。无需设备。
