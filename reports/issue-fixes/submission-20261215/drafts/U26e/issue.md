**编译正确性缺陷。** 在 P800 上运行普通 Triton `tl.sum(x, axis=0)`，8×1024 输入应得到 1024 个列和。输入中间代码通过验证，进入 `UnrollControl` 后，输出被缩成 128 列，下一步却仍要求 1024 列，报 `convert_layout` 输入与结果形状不一致。

外层循环每次处理一行并保留所有输出列。核内展开又把这一行按 128 列切成八块，将同一位置的值合并。列 0 和列 128 本应各自累计八行，却被放进同一槽。只有被切分的维度也是归约轴时才允许这种合并。TLE 逐列归约还需要暂存对齐、DMA 布局和索引归属一致。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/lib/Dialect/TritonXPU/Transforms/UnrollControl.cpp#L3325)

```mermaid
flowchart TD
    A["普通输入 8 行 × 1024 列，沿轴 0 求和"] --> B["把八个独立列块合到相同槽"]
    B --> C["只剩 128 列，后续要求 1024 列"]
    A --> D["归约轴判断后保留完整输出列"]
    D --> E["1024 列分别累计，编译与数值检查通过"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U26e-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_plain_kl3_column_reduction.py test_reduce_scratch_allocation.py test_tle_axis_reduction.py
```

原例有 128 个程序块，合计 1,048,576 个输入、131,072 个列和。卡 4、6 载入同一机码和输入，全部列和都与 CPU FP64、同卡 eager FP32 完全一致，输入和输出哨兵完整。六项主机检查、48 项普通归约与 90 项 TLE 回归在卡 6 冷缓存通过。复现包保留独立 pass 输入和重放脚本。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 普通 FP32 8×1024 逐列归约 | 编译失败 | 131,072 个列和完全一致 |
| 普通归约数值用例 | 6/48 通过 | 48/48 通过 |
| TLE 归约数值用例 | 21/90 通过 | 90/90 通过 |
| 卡 6 冷缓存完整回归 | — | 144 项通过，50.48 秒 |

卡 7 的后续探测停在三元素 eager 加法后的首次同步，归约内核尚未发射。卡 4、6 用固定机码和输入通过，卡 6 完成冷缓存回归。设备侧等待的具体原因仍待确认，逐步回执收在附件的 `ordinary-axis0/card-comparison/`。

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，8×1024 原例布局形状冲突，普通回归仅 6/48 通过。应用候选改动后，131,072 个列和全对，无输入或哨兵变化。普通 48/48、TLE 90/90、缓存检查 6/6。
