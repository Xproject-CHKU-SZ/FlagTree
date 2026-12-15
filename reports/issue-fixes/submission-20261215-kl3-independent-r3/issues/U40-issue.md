# [XPU] SDNN 填充 BF16 常量失败

> 关联 PR 通过。F24，统计需 rows-after-1643，负零需 U33 与 U37。 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 [R3 回执](../evidence/dependencies/claims/rounding/receipt.json)

**错误定位**　`SDNNRounding.cpp`　将单纯的 BF16 常量写回送入不支持的算术转换。

**影响**　非零值可能中断编译，负零可能变成正零。

**修复建议**　只对已证明仅填充和搬运的路径保留 16 位载荷。

**对照结果**　填充与独立运算检查为原版 0/12，类型与舍入组合 3/12，补齐行布局后 3/12，再区分正负零的 JIT 缓存键后 12/12。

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

**验证依据**　[U40](../evidence/U40.json)　·　[分项记录](../results.csv)

</details>
