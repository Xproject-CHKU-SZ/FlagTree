# [XPU] 保留 BF16 常量位型并规范化 SDNN 的选择与掩码统计

> 关联 PR 待复核。F24 前置通过。自身实卡环境套件 60/108，填充 0/12、掩码统计 18/54、反转谓词编译 42/42，另有行保护二进制 3/3。 [逐 PR 回执](../evidence/pr-verification/rounding/receipt.json) 下文旧版和组合数据仅供对照。

**修改**

- 只对已证明仅填充和搬运的路径保留 16 位载荷。
- 直接用 APFloat 转换，避免十进制文本往返。
- 限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。
- 只在掩码完全一致且最终链单一使用时替换数据来源。
- 仅对可证明等价的分支交换操作数和比较谓词，保留其他使用点。

**问题与影响**

- `KL3Storage.cpp`　将单纯的 BF16 常量写回送入不支持的算术转换。非零值可能中断编译，负零可能变成正零。
- `ir.cc`　get_bf16 先用六位小数的字符串表示浮点数。1e−9 在转换前变成零，边界值舍入错误。
- `SDNNRounding.cpp`　后端缺少对单位权重三结果归约的等价实现。同一归一化图在 tt.reduce 停止编译。
- `SDNNRounding.cpp`　末端减法原地覆盖仍供归约读取的共享缓冲。相同掩码下等价的归一化表达式输出不同。
- `SDNNRounding.cpp`　转换阶段翻转单元素比较时未正确处理常量真分支。空计数保护表达式触发编译器异常。

**历史对照**

- 填充与独立运算检查为原版 0/12，类型与舍入组合 3/12，补齐行布局后 3/12，再区分正负零的 JIT 缓存键后 12/12。
- 掩码单样本统计检查为原版 0/54，类型与舍入组合 18/54，再补齐行布局和同步 54/54。再加 JIT 修订为 54/54。
- 原版整组编译进程中止，未计通过率。修订后反转谓词和二进制检查 45/45。

完整设备验证需要 #1643、SDNN 行处理及区分正负零的 JIT 缓存键。反转谓词的编译检查仅在支持该接口的修订版运行。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

<details>
<summary>验证步骤</summary>

解压 `rounding-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sdnn_bf16_fill.py test_sdnn_masked_welford.py
# 选择谓词检查需要修订版编译器
python3 -m pytest -q test_xpu_sdnn_row_select.py
```

**验证依据**　[U40](../evidence/U40.json)、[U42](../evidence/U42.json)、[M172](../evidence/M172.json)、[M180](../evidence/M180.json)、[M173](../evidence/M173.json)　·　[分项记录](../results.csv)

**补丁顺序**　先应用 `F24.patch`，再应用 `rounding-after-1643.patch`。

[应用清单](../series/rounding.series)　·　[原稿对照顺序](../series/typed-keys.series)　·　[其他基线与兼容关系](../compatibility.md)

- [rounding-after-1643.patch](../patches/rounding-after-1643.patch) SHA-256 `3e487a2694d92eb011c89c35c16b4bc38308e68e442d578534dcb91733076011`

**前置补丁**

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`

</details>
