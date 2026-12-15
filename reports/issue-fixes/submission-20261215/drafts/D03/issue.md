**编译缓存问题。** 同一个 FP32 加一内核，先用固定网格 `(4,)` 预热四次，再用四个分别创建、都返回 `(4,)` 的回调预热。缓存项依次为 `1、1、1、1、2、3、4、5`，五份设备二进制内容相同。预期八次都复用一个缓存项。

`JITFunction.run` 在求值启动网格之前，用回调对象的身份计算特化键。相同网格因回调对象不同而产生新键。先绑定参数并求值网格，再按得到的维度建键，可以复用已有产物。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/python/triton/runtime/jit.py#L744)

```mermaid
flowchart TD
    A["四个新回调都返回 (4,)"] --> B["按函数对象身份建缓存键"]
    B --> C["同一内核留下五个缓存项"]
    A --> D["先求值 grid，再按维度建键"]
    D --> E["八次预热都复用一个缓存项"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `D03-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
python -m pytest -q test_xpu_callable_grid_cache.py
```

复测还检查了实际发射、回调返回元组或列表、网格变化、静态与动态缓存、autotune 和闭包回收。这里记录的是编译缓存行为。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 八次预热后的缓存项数 | 1, 1, 1, 1, 2, 3, 4, 5 | 1, 1, 1, 1, 1, 1, 1, 1 |
| 另外六项缓存回归 | — | 6 项通过 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，8 次预热产生 5 个缓存项，0/6 通过。应用候选改动后，缓存项保持为 1，6/6 通过。
