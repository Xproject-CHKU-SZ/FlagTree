# [XPU] 按行分派二维短行逐点计算

> PR 待复核，暂缓提交。suite3 离线编译或 IR 25/25。缺可采信完整套件。25 项分工与编译检查未覆盖设备越界保护区。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/M68/receipt.json)

**修改**　同宽逐点短行按行分派核心，保留显式设置和其他布局。

**原因与影响**　`CoreTiling.cpp`　默认按列分配核心时，部分核心超出了短行的逻辑宽度。二维短行逐点核可能越界写入。

**原稿验证记录**　短行核编译和分工检查 5/25 → 25/25。

尚未根据这组编译检查推算吞吐收益。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>验证步骤</summary>

解压 `M68-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_pipeline_contracts.py -k short_row_distribution
```

**验证依据**　[M68](../evidence/M68.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `M68.patch`。

[应用清单](../series/M68.series)　·　[原稿对照顺序](../series/M68.series)　·　[其他基线与兼容关系](../compatibility.md)

- [M68.patch](../patches/M68.patch) SHA-256 `f98dd6d7ee8b1114639ae1d578572c5d2fc441b03af32abb4601365bc2f307b8`

</details>
