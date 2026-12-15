**数值正确性缺陷。** 600×40,999 的 FP16 或 BF16 输入逐行求和，首行正确值为 122,994，官方版得到 125,949，两种 dtype 各有 600 行错误。行尾不足一块时，描述符 DMA 只写有效前缀，复用的本地内存尾部还保留上一块的数据，这些值也被计入行和。

最后一块按 1024 列计算，只有 39 个有效元素。描述符指定零填充或 NaN 填充时，其余位置都应写入指定值。当前拷贝只夹紧传输长度，主机描述符降成基址时还丢失了 NaN 填充模式。修复需要传递填充模式，并在短 DMA 完成后填满未覆盖部分。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L4622)

```mermaid
flowchart TD
    A["行尾只剩 39 个元素，复制到 1024 列 tile"] --> B["DMA 只覆盖前缀，本地内存尾部仍是旧值"]
    B --> C["首行求和 125,949，正确值 122,994"]
    A --> D["等待短 DMA 完成，再填充剩余位置"]
    D --> E["FP16 与 BF16 的 600 行全部正确"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U26c-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python large.py result-fp16.json float16
python large.py result-bf16.json bfloat16
python -m pytest -q test_xpu_descriptor_lm_padding.py
```

卡 4 使用原版和单补丁版独立重放上述大形状，输入逐字节相同。29 项填充检查覆盖 FP16、BF16、FP32、INT32，浮点零/NaN 填充，外层尾块和同步、显式等待的异步拷贝。证据包含两份构建指纹。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| FP16 错行数 / 600 | 600 | 0 |
| BF16 错行数 / 600 | 600 | 0 |
| 首行和，正确值 122,994 | 125,949 | 122,994 |
| 完整、部分与空 tile 填充 | 7/29 通过 | 29/29 通过 |
| 输出哨兵错误数 | 0 | 0 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，600×40,999 的 FP16、BF16 各错 600 行，回归 7/29。应用候选改动后，两种精度均为 0 错行，29/29 通过。
