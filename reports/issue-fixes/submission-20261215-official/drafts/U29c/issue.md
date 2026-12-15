### 问题定位
构建选错设备库，SDNN 逐行标量运算另有布局偏差。

### 错误后果
原式缺少 math_rsqrt，换成 1/sqrt 后仍算错。

### 如何解决
建议链接匹配的设备库，再修正行缓冲布局和逐行广播。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。两版均缺 math_rsqrt。原版换用 1/sqrt 后有 456,251 项超差，cluster 原式为 0。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
