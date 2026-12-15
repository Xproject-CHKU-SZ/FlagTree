**精度问题。** 官方教程对 512×1024 的 FP32 输入做 LayerNorm，每行带约 1000 的公共偏置，`eps=0.001`。单位缩放、零偏置时，对照同输入的 CPU FP64 结果，524,288 个输出中有 191 个超过 `atol=rtol=3e-4`。

直接对高偏置的行求和会损失影响均值的小量，随后相减与归一化放大偏差。先减去该行首元素，在相对坐标中求均值、方差与归一化值，写均值时再加回原点，可减少这类抵消误差。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/python/tutorials/05-layer-norm.py#L73)

```mermaid
flowchart TD
    A["每行约 1000 的公共偏置与小波动"] --> B["直接累计原始值，再减均值"]
    B --> C["191 个前向输出超过容差"]
    A --> D["先减行首元素，再在相对坐标计算"]
    D --> E["相同输入零超差，随机仿射对照也通过"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。先将 `FLAGTREE_SRC` 设为要验证的官方或补丁源码目录。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U20-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python repro.py
```

两次运行使用同一实际输入和仿射参数，只替换教程前向公式。验收范围为教程前向算子。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 单位仿射参数的超差数 | 191 / 524,288 | 0 / 524,288 |
| 随机仿射参数的超差数 | 0 | 0 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，单位仿射下 524,288 个输出中 191 个超差。应用候选改动后，中心化后 0 个超差，随机仿射前后均为 0。
