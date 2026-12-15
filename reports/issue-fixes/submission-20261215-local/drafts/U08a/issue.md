**编译在 tt.addptr 的布局检查处中止。**

**定位**　循环结果丢失行索引来源，指针与偏移布局不同（`CoreTiling · tt.addptr`）。

**修复建议**　从输出指针追踪行索引。暂可将循环状态保留为二维。

**复现结果**　原始 IR 在两版均失败，二维分母对照均无超差。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

**本地候选**　独立索引补丁在 c85deb785 已过原 IR 和两轮 4、8、16 行回归。当前基线仅复核补丁应用。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
