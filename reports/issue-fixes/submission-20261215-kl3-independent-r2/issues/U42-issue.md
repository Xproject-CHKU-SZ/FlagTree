# [XPU] BF16 字面量被提前截断

> 关联 PR 待复核。F24 前置通过。自身实卡环境套件 60/108，填充 0/12、掩码统计 18/54、反转谓词编译 42/42，另有行保护二进制 3/3。 [逐 PR 回执](../evidence/pr-verification/rounding/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`ir.cc`　get_bf16 先用六位小数的字符串表示浮点数。

**影响**　1e−9 在转换前变成零，边界值舍入错误。

**修复建议**　直接用 APFloat 转换，避免十进制文本往返。

**对照结果**　填充与独立运算检查为原版 0/12，类型与舍入组合 3/12，补齐行布局后 3/12，再区分正负零的 JIT 缓存键后 12/12。

完整对照在 #1643 和类型修订上补齐 SDNN 行布局与同步，并区分正负零缓存键。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `rounding-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py
```

**验证依据**　[U42](../evidence/U42.json)　·　[分项记录](../results.csv)

</details>
