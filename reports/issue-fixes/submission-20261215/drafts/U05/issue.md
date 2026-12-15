**数值正确性缺陷。** FP32 `tanh` 在大幅值处应趋近 +1 或 −1，标量实现却可能返回 NaN。靠近零时，普通与 TLE 路径还会丢失输入的有效位或符号，包括把负零变成正零。

标量公式计算指数商，饱和区可能出现无穷除以无穷。标量与向量公式在零附近有相近量相减的抵消。可为极小输入直接返回原位型，为饱和标量返回带符号的 1，并在向量的小输入区间使用奇多项式。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/device/trigonometric.xpu#L1211)

```mermaid
flowchart TD
    A["饱和输入、负零与极小 FP32 输入"] --> B["指数商溢出或相近量相减"]
    B --> C["NaN、零的符号错误或精度损失"]
    A --> D["分段处理饱和、极小值与小向量输入"]
    D --> E["四条路径的数值和逐位检查通过"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U05-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_kl3_tanh_saturation.py
```

普通与 TLE 各测试默认、强制标量两条路径，每条 91,136 个 FP32 输入。数值参考为 CPU FP64 tanh 转回 FP32，`rtol=2e-6、atol=1e-7`。每条路径另对 10,415 个极小结果逐位核对，对 28,648 个饱和结果精确核对，并检查 NaN 分类。补丁后上述错误计数均为 0。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 原严格回归，四条路径 | 1/4 通过 | 4/4 通过 |
| 扩展回归，四条路径 | 0/4 通过 | 4/4 通过 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，普通及 TLE 的默认、标量路径均失败。应用候选改动后，4/4 通过，每条路径覆盖 91,136 个 FP32 输入。
