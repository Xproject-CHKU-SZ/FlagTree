### 问题定位
独立 FP32 sigmoid 的数据搬运和 JIT 发射有额外开销。

### 错误后果
419 万元素的同卡对照中，输出一致，调用耗时高于 eager。

### 如何解决
建议先测发射开销，再评估双缓冲预取。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。419 万元素，含 JIT 调用中位耗时 101.38 → 111.21 µs，同轮 eager 分别为 66.60 和 71.30 µs。两版输出均一致。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U19-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python repro.py
```

</details>
