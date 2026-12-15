# [XPU] 保留 BF16 常量位型并规范化 SDNN 的选择与掩码统计

> 关联 PR 通过。F24，统计需 rows-after-1643，负零需 U33 与 U37。 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 [R3 回执](../evidence/dependencies/claims/rounding/receipt.json)
| 验收项 | 核对记录 |
|---|---|
| 最小前置与配套 | F24，统计需 rows-after-1643，负零需 U33 与 U37 |
| 前置结果 | 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 |
| 本片贡献 | 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 |
| 组合结果 | 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 |

从官方基线 `c4133920e` 按 [F24 → rows-after-1643 → rounding-after-1643 → U33 → U37](../series/r3-full.series) 应用。目标树 `7f0466a64bce9ac7b64e2e635064e45cf10dfaac`。

2733ccde8b5c 行统计 54/54、填充 0/12、谓词及行保护 45/45。8e29a9f0131a 填充与常量各 12/12、统计 18/54。两支单独均未全过。先走负零分支再加行片，或把 rounding 放到最后，都到达本轮实测的 7f0466a64bce。

**实测与对照**　[r3full-union](../evidence/dependencies/r3full-union/receipt.json) · [rounding-device](../evidence/closeout/r2-gaps/rounding-device/receipt.json) · [r3rows-round](../evidence/dependencies/r3rows-round/receipt.json) · [r3jonly-both](../evidence/dependencies/r3jonly-both/receipt.json) · [r3rr-both](../evidence/dependencies/r3rr-both/receipt.json) · [r3sign-roundsign](../evidence/dependencies/r3sign-roundsign/receipt.json) · [proof.json](../evidence/dependencies/proof.json) · [rounding](../evidence/pr-verification/rounding/receipt.json)


**修改**

- 只对已证明仅填充和搬运的路径保留 16 位载荷。
- 直接用 APFloat 转换，避免十进制文本往返。
- 限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。
- 只在掩码完全一致且最终链单一使用时替换数据来源。
- 仅对可证明等价的分支交换操作数和比较谓词，保留其他使用点。

**问题与影响**

- `SDNNRounding.cpp`　将单纯的 BF16 常量写回送入不支持的算术转换。非零值可能中断编译，负零可能变成正零。
- `ir.cc`　get_bf16 先用六位小数的字符串表示浮点数。1e−9 在转换前变成零，边界值舍入错误。
- `SDNNRounding.cpp`　后端缺少对单位权重三结果归约的等价实现。同一归一化图在 tt.reduce 停止编译。
- `SDNNRounding.cpp`　末端减法原地覆盖仍供归约读取的共享缓冲。相同掩码下等价的归一化表达式输出不同。
- `SDNNRounding.cpp`　转换阶段翻转单元素比较时未正确处理常量真分支。空计数保护表达式触发编译器异常。

**历史对照**

- 填充与独立运算检查为原版 0/12，类型与舍入组合 3/12，补齐行布局后 3/12，再区分正负零的 JIT 缓存键后 12/12。
- 掩码单样本统计检查为原版 0/54，类型与舍入组合 18/54，再补齐行布局和同步 54/54。再加 JIT 修订为 54/54。
- 原版整组编译进程中止，未计通过率。修订后反转谓词和二进制检查 45/45。

R3 在 F24、行修订及 rounding 后同时加入 U33 与 U37，覆盖缓存键与常量构造。反转谓词的编译检查仅在支持该接口的修订版运行。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

<details>
<summary>验证步骤</summary>

解压 `rounding-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py test_xpu_signed_constant.py
```

**验证依据**　[U40](../evidence/U40.json)、[U42](../evidence/U42.json)、[M172](../evidence/M172.json)、[M180](../evidence/M180.json)、[M173](../evidence/M173.json)　·　[分项记录](../results.csv)

**验收顺序与 SHA-256**　自身补丁为 `rounding-after-1643.patch`。

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [rows-after-1643.patch](../patches/rows-after-1643.patch) SHA-256 `4a4909f488e615c5efb776b3fea43fd21966029ac2c75060a8182099cacd3b28`
- [rounding-after-1643.patch](../patches/rounding-after-1643.patch) SHA-256 `3e487a2694d92eb011c89c35c16b4bc38308e68e442d578534dcb91733076011`
- [U33.patch](../patches/U33.patch) SHA-256 `40b7f60a84c3225ef9929ed952f8fd35ad5a877de3c750ee7ff3c1791ce5da55`
- [U37.patch](../patches/U37.patch) SHA-256 `59a656b69316a9da013b1a3bc79196d9ab10d4410e1b19ffec6323cf697d6cc6`

</details>

[本轮完整输入](../repro/rounding-r3-repro.zip)　使用独立缓存，取得 P800 租约且原生自检通过后，再执行对应回执的 args。

[行统计序列](../series/sdnn-rounding.series) · [负零序列](../series/rounding-sign.series) · [分路径对照](../dependencies.md)
