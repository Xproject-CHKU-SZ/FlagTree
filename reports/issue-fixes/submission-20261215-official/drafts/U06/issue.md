### 问题定位
SDNN 归约结果紧密存放，消费者却按固定行距取值。

### 错误后果
多行仿射 LayerNorm 可能取错行或复用首行分母。

### 如何解决
建议统一行布局，按行取分母，再核对单行和乘倒数变体。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。原版 SDNN 最大绝对误差 11.80043，cluster 为 1.91×10⁻⁶。组合版仍有错值。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U06-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
