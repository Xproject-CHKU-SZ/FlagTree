# [XPU] 单元素选择的常量真分支使编译退出

> 关联 PR 通过。F24，统计需 rows-after-1643，负零需 U33 与 U37。 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 [R3 回执](../evidence/dependencies/claims/rounding/receipt.json)

**错误定位**　`SDNNRounding.cpp`　转换阶段翻转单元素比较时未正确处理常量真分支。

**影响**　空计数保护表达式触发编译器异常。

**修复建议**　仅对可证明等价的分支交换操作数和比较谓词，保留其他使用点。

**对照结果**　原版整组编译进程中止，未计通过率。修订后反转谓词和二进制检查 45/45。

原版缺少反转谓词接口。修订版编译检查以 #1643 为前置。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 测试机 · 不发射设备内核

<details>
<summary>复现步骤</summary>

解压 `rounding-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py test_xpu_signed_constant.py
```

**验证依据**　[M173](../evidence/M173.json)　·　[分项记录](../results.csv)

</details>
