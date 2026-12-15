**原式无法链接，改写成 1/sqrt 后仍有数值错误。**

**定位**　设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差（`设备库 · SDNN 广播`）。

**修复建议**　先链接匹配的设备库，再分别修正行缓冲布局和逐行广播。

**复现结果**　两版均缺符号。原版改写后超差 456,251 项，cluster 原式为 0。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

**本地候选**　P22、N17 同时修正设备库和逐行广播后各过 19/19。两者均为累计构建。

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U29c-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python reproduce.py
```

</details>
