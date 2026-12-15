**兼容性错误。** 活动设备为 P800 时，调用方显式传入 `GPUTarget("cuda", 86, 32)`，后端尝试编译到 `xpu86-baidu-none-gnu`，LLVM 报找不到目标。改用驱动报告的 KL3 目标，同一份求和内核可以得到 561。

XPU 后端直接用传入的 arch 拼接 LLVM triple。这个调用来自 CUDA 兼容接口，活动驱动实际报告的是 `arch=3、warp_size=1`。应在已确认活动 XPU 为 KL3 时解析这个兼容别名。 [官方实现](https://github.com/flagos-ai/FlagTree/blob/92f8c7574fafe47bc8ff49294183d5168e01de11/third_party/xpu/backend/compiler.py#L813)

```mermaid
flowchart TD
    A["P800 上显式传 cuda / 86 / 32"] --> B["把 arch=86 直接拼入编译目标"]
    B --> C["找不到 xpu86，编译失败"]
    A --> D["检查活动 XPU 驱动并解析为 KL3"]
    D --> E["显式目标和原生目标均得到 561"]
```

## 在 P800 上复现（12 月 10 日）

12 月 10 日复测使用 P800/KL3、Python 3.10、PyTorch 2.9.0+cu129 和 FlagTree XPU Release 构建，主机 LLVM 22.1.8、设备工具链 XTDK LLVM 19。选择空闲卡，在附件解压目录用空缓存运行。[官方基线 62a0f6c04](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · 复现附件 `U12-repro.zip`

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python repro.py
```

两组都对 1 到 33 的整数求和，参考为 561。补丁后两个请求都解析到同一活动 KL3 设备。

| 检查项 | 官方版 | 补丁版 |
|---|---|---|
| 显式 SM86 兼容目标 | 找不到 xpu86 目标 | 得到 561 |
| 驱动报告的原生 KL3 目标 | 得到 561 | 得到 561 |

12 月 12 日在 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) 的独立复测中，显式 SM86 误选 xpu86，LLVM 19 报错，原生 KL3 得 561。应用候选改动后，两种入口均解析为 KL3，结果均为 561。
