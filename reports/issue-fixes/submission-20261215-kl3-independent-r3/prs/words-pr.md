# [XPU] 在类型提升前保留取负符号与等宽张量的位型

> 关联 PR 通过。F24 → U38-after-rounding，正负零另需 jit-after-typed。 U38 短序列 40/40。加 words 后正负零 0/12。 words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 [R3 回执](../evidence/dependencies/claims/words/receipt.json)
| 验收项 | 核对记录 |
|---|---|
| 最小前置与配套 | F24 → U38-after-rounding，正负零另需 jit-after-typed |
| 前置结果 | U38 短序列 40/40。加 words 后正负零 0/12。 |
| 本片贡献 | words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 |
| 组合结果 | 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 |

从官方基线 `c4133920e` 按 [F24 → U38-after-rounding → words-after-U38 → jit-after-typed](../series/short-words-jit.series) 应用。目标树 `bd35dd6fb9c32aa9b2519c3d399b0855fdcf5d54`。

jit-after-typed 的 5 段文件差异与 U33 对应文件逐字节一致，省去与 U38 冲突的 driver.py。实卡 jit.py 为 91d2a98f2ab4043c1a7cb7d6474d9d8ac16c8ca7e33dbd835da92f85c79600cb。勿再叠加完整 U33 或 U37。

**实测与对照**　[r3signed-wordall](../evidence/dependencies/r3signed-wordall/receipt.json) · [r3words-constant](../evidence/dependencies/r3words-constant/receipt.json) · [r3u38-coverage](../evidence/dependencies/r3u38-coverage/receipt.json) · [proof.json](../evidence/dependencies/proof.json) · [order.json](../evidence/dependencies/order.json) · [words](../evidence/pr-verification/words/receipt.json)


**修改**

- cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。
- 先检查使用链，对纯位搬运保留 16 位载荷和掩码。
- 同形、同布局、等位宽时规范化为 tt.bitcast。

**问题与影响**

- `semantic.py`　用正零减输入，在标量与向量路径得到不同的零符号。改变分块可能改变浮点输出的符号位。
- `KL3Elementwise.cpp`　将纯载荷链误判为需要提升到 FP32 的算术。16 位重解释失效，零和非有限值的位型可能改变。
- `KL3Elementwise.cpp`　导入的 arith.bitcast 未进入后端已支持的位转换路径。含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**历史对照**

- 设备取负位型 7/24 → 24/24。
- 位重解释编译 0/6 → 6/6。

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达[相同终点](../series/words-last.series)，只计一次实卡回执。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

<details>
<summary>验证步骤</summary>

解压 `words-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_elementwise_words.py test_xpu_signed_constant.py test_xpu_tensor_bitcast.py test_reinterpret.py
```

**验证依据**　[U39](../evidence/U39.json)、[U44](../evidence/U44.json)、[M171](../evidence/M171.json)　·　[分项记录](../results.csv)

**验收顺序与 SHA-256**　自身补丁为 `words-after-U38.patch`。

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [U38-after-rounding.patch](../patches/U38-after-rounding.patch) SHA-256 `46b358328fc88203e72f33728349e43aaf36c6f1dc1ce03207cabb15fd3f7615`
- [words-after-U38.patch](../patches/words-after-U38.patch) SHA-256 `214bd28e9b416c2df49de03c5beef906c67473adebec2ea053bc9dcb64ba069b`
- [jit-after-typed.patch](../patches/jit-after-typed.patch) SHA-256 `b4df08431fbe5414a6d153e89e83cd3a001727b25cb8a43e0f760edf68c5c829`

</details>

[本轮完整输入](../repro/words-r3-repro.zip)　使用独立缓存，取得 P800 租约且原生自检通过后，再执行对应回执的 args。
