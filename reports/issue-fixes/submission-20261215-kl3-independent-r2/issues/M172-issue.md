# [XPU] SDNN 无法降低掩码单样本 Welford

> 关联 PR 待复核。F24 前置通过。自身实卡环境套件 60/108，填充 0/12、掩码统计 18/54、反转谓词编译 42/42，另有行保护二进制 3/3。 [逐 PR 回执](../evidence/pr-verification/rounding/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`SDNNRounding.cpp`　后端缺少对单位权重三结果归约的等价实现。

**影响**　同一归一化图在 tt.reduce 停止编译。

**修复建议**　限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。

**对照结果**　掩码单样本统计检查为原版 0/54，类型与舍入组合 18/54，再补齐行布局和同步 54/54。再加 JIT 修订为 54/54。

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

**验证依据**　[M172](../evidence/M172.json)　·　[分项记录](../results.csv)

</details>
