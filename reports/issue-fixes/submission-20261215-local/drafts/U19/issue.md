**419 万个 FP32 输出一致，但两版耗时均高于同轮 eager。**

**定位**　当前计时同时包含 JIT 调用和执行，尚未分离主要开销（`JIT 发射与设备搬运`）。

**修复建议**　分开测量发射与内核耗时，再评估连续输入的双缓冲预取。

**复现结果**　原版 101.38 对 66.60 µs，组合版 111.21 对 71.30 µs。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

**本地候选**　连续输入优化在 c85deb785 的含 JIT 耗时从 91.212 降至 65.486 µs，仍高于同轮 eager 的 60.146 µs。19 项组合另有兼容增量，仅验补丁应用和语法。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U19-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python repro.py
```

</details>
