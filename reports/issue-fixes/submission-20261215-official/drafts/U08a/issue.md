### 问题定位
在线 Softmax 的循环结果丢失了行索引来源。

### 错误后果
地址计算两侧布局不同，CoreTiling 在 tt.addptr 失败。

### 如何解决
建议从输出指针追踪行索引。临时可将循环状态保留为二维。

> [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · P800 原版与 19 项组合对照。两版的原始 IR 均在 tt.addptr 报布局错误，二维分母对照均无超差。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
