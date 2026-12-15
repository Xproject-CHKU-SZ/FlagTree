**编译正确性缺陷。** 在内核中构造源、目标描述符，复制 15×128 个 BF16 元素。源行距为 144，目标行距为 160，复制从非零列偏移开始。官方版在 `ConvertTritonXPUToLLVM` 报 `failed to legalize operation tt.make_tensor_descriptor`，复制尚未执行。

描述符构造缺少后端转换规则。本例的 DMA 使用方另外携带范围、行距和偏移，描述符本身可转换为类型匹配的全局内存基址。预期复制区逐位等于源切片，区外预填的 −17 保持完整。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Conversion/TritonXPUToLLVM/TritonXPUToLLVM.cpp#L192)

```mermaid
flowchart TD
    A["合法的源与目标 BF16 描述符"] --> B["转换遇到核内描述符构造"]
    B --> C["缺少转换规则，复制前中止"]
    A --> D["使用类型匹配的全局内存基址"]
    D --> E["15×128 复制逐位正确，区外哨兵完好"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U13-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

仅应用描述符转换补丁并重建后端后，复制区域和全部区外哨兵均通过。验收覆盖这条带行距 DMA 消费路径。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 带行距的 15×128 BF16 复制 | 描述符转换失败 | 逐位一致 |
| 复制区外哨兵 | 内核未发射 | 全部完好 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，ConvertTritonXPUToLLVM 留下未转换的操作，复制无法执行。应用候选改动后，15×128 目标区域逐项一致，区域外哨兵完好。
