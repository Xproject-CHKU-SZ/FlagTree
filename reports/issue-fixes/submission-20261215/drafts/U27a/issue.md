**编译正确性缺陷。** 同一份 64×256 FP32 行归约，测试每核 32/64 字节与一、二、三级流水。只有每核 32 字节、三级流水失败，`packLLElements` 报 `expected !llvm.ptr<2> but got !llvm.ptr`。

三级流水的轮转缓冲区位于共享地址空间 2，标量地址计算却硬编码默认地址空间 0。后续打包发现指针类型与缓冲区不一致。地址计算应继承当前缓冲区的 LLVM 指针类型。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/lib/Conversion/TritonXPUToLLVM/LoadStoreOpToLLVM.cpp#L4859)

```mermaid
flowchart TD
    A["每核 32 字节，三级流水"] --> B["共享缓冲区地址计算生成默认空间指针"]
    B --> C["ptr<2> 与 ptr 不匹配，编译中止"]
    A --> D["继承当前缓冲区的指针类型"]
    D --> E["六组配置均编译并得到正确行和"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U27a-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

补丁后六组均成功编译，各自的 64 个行和逐项等于参考值。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 每核 32 字节，三级流水 | 指针地址空间不匹配 | 64 行全部正确 |
| 其余五组配置 | 全部正确 | 全部正确 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，6 种组合中仅每核 32 B、三级流水失败。应用候选改动后，6/6 通过，每组 64 个行和均正确。
