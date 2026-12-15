# [XPU] SDNN 无法降低掩码单样本 Welford

> 关联 PR 通过。F24，统计需 rows-after-1643，负零需 U33 与 U37。 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 [R3 回执](../evidence/dependencies/claims/rounding/receipt.json)

**错误定位**　`SDNNRounding.cpp`　后端缺少对单位权重三结果归约的等价实现。

**影响**　同一归一化图在 tt.reduce 停止编译。

**修复建议**　限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。

**对照结果**　掩码单样本统计检查为原版 0/54，类型与舍入组合 18/54，再补齐行布局和同步 54/54。再加 JIT 修订为 54/54。

完整对照在 #1643 和类型修订上补齐 SDNN 行布局与同步，并区分正负零缓存键。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `rounding-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py test_xpu_signed_constant.py
```

**验证依据**　[M172](../evidence/M172.json)　·　[分项记录](../results.csv)

</details>
