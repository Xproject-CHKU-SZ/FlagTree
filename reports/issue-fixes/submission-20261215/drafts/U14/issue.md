**编译正确性缺陷。** 同一份 64×1024 BF16 Bias + GELU 输入，把读取与写回各切换为普通全局指针或描述符 DMA。原版只通过两端都使用 DMA 的一组，另外三组在发射前报 `tt.load` 或 `tt.store` 的值类型与指针类型不匹配。

TLE 在本地计算中把 BF16 寄存器提升为 FP32，普通全局读写仍要求 BF16 的内存边界。可在类型提升之前，将能证明连续、对齐的二维 BF16 tile 经描述符 DMA 放入私有本地内存，计算完成后再按 BF16 写回。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/lib/Conversion/TritonToTritonXPU/TritonToTritonXPUPass.cpp)

```mermaid
flowchart TD
    A["同一 BF16 Bias + GELU，四种读写组合"] --> B["普通指针参与 BF16 寄存器提升"]
    B --> C["三组类型检查失败，仅双 DMA 可运行"]
    A --> D["连续对齐 tile 经私有内存和描述符 DMA"]
    D --> E["两种形状共 8/8 通过，哨兵完好"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U14-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

原版在卡 5、补丁在卡 6。补丁覆盖 64×1024、32×512 两种形状和四种读写组合，参照 CPU 上同操作数的 GELU 计算后转 BF16，门槛为 `abs(actual-ref) <= 0.03 + 0.003*abs(ref)`，最大绝对差 0.03125。另有 11 项编译准入对照。实现依赖核内描述符的转换。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 原 64×1024 形状 | 1/4 通过 | 4/4 通过 |
| 两种形状合计 | — | 8/8 通过 |
| 超出 BF16 算子容差的元素数 | — | 0 / 327,680 |
| 输入和输出哨兵 | — | 全部完好 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，两种形状只有全 DMA 路径通过，共 2/8。应用候选改动后，8/8 通过，另有 11 项编译条件检查通过。
