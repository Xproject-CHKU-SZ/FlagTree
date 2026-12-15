# [XPU] 为连续 FP32 激活增加带边界检查的双缓冲路径

> 官方独立验证通过。激活边界 43/43。419 万元素最大绝对差 0。16 次中位核 81.43 µs、eager 70.50 µs，仍慢于 eager。 [逐 PR 回执](../evidence/pr-verification/U19/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　仅在满足布局和宽度条件时采用双缓冲预取。其他输入沿用通用路径。

**原因与影响**　`CoreTiling.cpp · LoopGrid.cpp · compiler.py`　当前计时同时包含 JIT 调用和执行，尚未分离主要开销。419 万个 FP32 输出正确，但端到端耗时高于同卡 eager。

**历史对照**　419 万元素、16 次采样的中位耗时为原版 102.87 µs、候选 85.55 µs。同轮 eager 分别为 66.38、70.34 µs。最大绝对差为 0，激活回归 43/43。

候选仍慢于 eager。两次取样分开运行，不能把耗时差全部归因于内核。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立补丁，含 JIT 调用

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U19-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
XPU_EVENT_KL3_ENABLE=1 python3 repro.py
```

```bash
python3 -m pytest -q test_dense_activation.py
```

**验证依据**　[U19](../evidence/U19.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U19.patch`。

[应用清单](../series/U19.series)　·　[原稿对照顺序](../series/U19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U19.patch](../patches/U19.patch) SHA-256 `553292d4457e82ac1154f907dee5e01f9c97b7439f573478f5dec0dc45839530`

</details>
