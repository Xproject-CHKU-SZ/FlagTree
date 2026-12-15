# [XPU] 短行逐点核分配了过多列核心

> 问题与修订分开处理。关联 PR 待复核。25 项分工与编译检查未覆盖设备越界保护区。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/M68/receipt.json)

**错误定位**　`CoreTiling.cpp`　默认按列分配核心时，部分核心超出了短行的逻辑宽度。

**影响**　二维短行逐点核可能越界写入。

**修复建议**　同宽逐点短行按行分派核心，保留显式设置和其他布局。

**对照结果**　短行核编译和分工检查 5/25 → 25/25。

尚未根据这组编译检查推算吞吐收益。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `M68-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
```

**验证依据**　[M68](../evidence/M68.json)　·　[分项记录](../results.csv)

</details>
