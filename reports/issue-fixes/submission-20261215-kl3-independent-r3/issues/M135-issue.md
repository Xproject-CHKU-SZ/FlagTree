# [XPU] 二分查找展开后循环状态宽度冲突

> 官方独立验证通过。沿用同树循环 21/21、池化 16/16，新增无 reshape 池化 16/16。 [逐 PR 回执](../evidence/pr-verification/loops/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`UnrollControl.cpp`　while 内部值已切片，条件和循环参数仍用整宽张量。

**影响**　bucketize 无法通过类型检查。

**修复建议**　统一切分循环参数、条件转交的值和退出结果。

**对照结果**　同一组循环与保护区用例 5/15 → 15/15。

同组用例会同时触及多处变换，按组统计。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `loops-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_region_tiles.py
```

**验证依据**　[M135](../evidence/M135.json)　·　[分项记录](../results.csv)

</details>
