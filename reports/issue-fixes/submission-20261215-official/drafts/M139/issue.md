### 问题定位
标量 erf 倒数表达式中的双精度常量触发软件除法。

### 错误后果
计算耗时增加，负零变成正零。

### 如何解决
建议改用 FP32 常量，零输入原样返回，同时核对误差上限。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 同进程切换原版与组合版设备库，交替测量 20 轮。恢复负零。中位耗时 319.79 → 278.54 µs。相对 CPU FP64 的最大绝对误差从 3.03×10⁻⁷ 增至 4.49×10⁻⁷，低于用例上限 6×10⁻⁷。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `M139-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_scalar_erf.py
```

配对计时可用 `python replay_erf_pair.py BASE_BITCODE CANDIDATE_BITCODE result.json`，前两个参数分别传入原版和候选版的设备库路径。

</details>
