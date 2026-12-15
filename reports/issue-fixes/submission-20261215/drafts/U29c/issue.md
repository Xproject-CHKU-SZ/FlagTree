**链接与数值问题。** 归一化内核在 SDNN 路径调用倒数平方根，链接器找不到 `xpu::math_rsqrt(float AS2*, float AS2*, int, int, int)`，内核无法发射。只把表达式换成 `1/sqrt` 可以链接，但仍有 456,251 个输出超过容差。

同输入的 cluster 原式零超差。应同时检查链接到的设备库、行缓冲布局与逐行广播。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/62a0f6c04a956e8a34265c917e42db5358288aa1/third_party/xpu/backend/compiler.py)

```mermaid
flowchart TD
    A["同输入的归一化内核"] --> B["SDNN 原式调用 math_rsqrt"]
    B --> C["链接缺符号，无法发射"]
    A --> D["SDNN 改为 1/sqrt"]
    D --> E["能链接，但 456,251 项超差"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U29c-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

此表第二、三列分别为编译结果和数值结果。三条路径使用相同输入，复现脚本同时记录链接错误与逐项误差。

| 路径 | 编译结果 | 数值结果 |
|---|---|---|
| SDNN 倒数平方根原式 | 缺少 math_rsqrt 符号 | — |
| SDNN 改写为 1/sqrt | 链接成功 | 456,251 项超差 |
| Cluster 倒数平方根原式 | 链接成功 | 零超差 |

## 后续定位

后续对照发现构建选中了上级目录的库。更换库后原式能链接，但仍有 456,257 项超差。按紧密行缓冲执行标量操作后，原式超差降到 0/524,288。此处统计的是换库后的原式，表中 456,251 来自改写为 `1/sqrt` 的另一条路径。
