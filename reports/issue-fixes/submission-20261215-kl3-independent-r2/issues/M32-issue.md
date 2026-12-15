# [XPU] 循环布尔归约无法使用大分块

> 官方独立验证通过。沿用同树循环 21/21、池化 16/16，新增无 reshape 池化 16/16。 [逐 PR 回执](../evidence/pr-verification/loops/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`UnrollControl.cpp`　循环携带的布尔累加器未随区域内的值一起缩小。

**影响**　isinf 与 any 组合在大分块编译失败，被迫回退。

**修复建议**　同步切分循环状态、条件和退出值，保持原始布尔语义。

**对照结果**　同一组循环与保护区用例 3/6 → 6/6。

同组用例会同时触及多处变换，按组统计。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_region_tiles.py
```

**验证依据**　[M32](../evidence/M32.json)　·　[分项记录](../results.csv)

</details>
