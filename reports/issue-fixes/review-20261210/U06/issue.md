**数值正确性问题。** 相同 FP32 输入、权重和偏置，在 P800 上运行多行仿射 LayerNorm。SDNN 路径与同卡 eager FP32 的最大绝对差为 11.80043，cluster 路径为 1.90735×10⁻⁶。

只切换后端即可重现差异。问题已缩小到 SDNN 的转换或设备实现，首个引入偏差的操作仍待定位。需要沿同一组中间操作数逐步对齐，cluster 可作为当前对照路径。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/backend/compiler.py)

```mermaid
flowchart TD
    A["同一组输入和仿射参数"] --> B["SDNN 执行路径"]
    B --> C["对照 eager FP32 最大差 11.80043"]
    A --> D["cluster 执行路径"]
    D --> E["最大差 1.90735e-6"]
```

## 在 P800 上复现

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · [复现脚本与结果](U06-repro.zip)

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

两列分别为 SDNN 与 cluster。附件同时运行两条后端并保存结果。

| 指标 | SDNN | Cluster |
|---|---|---|
| 对照同卡 eager FP32 的最大绝对差 | 11.80043 | 1.90735e-6 |
