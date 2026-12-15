# [XPU] 在类型提升前保留取负符号与等宽张量的位型

> 关联 PR 待复核。取负位型 24/24、指数范围 18/18，补丁自带正负零常量 0/12，JIT 缓存键混用正负零。F24 后的 rounding 仍有失败。 [逐 PR 回执](../evidence/pr-verification/words/receipt.json) 下文旧版和组合数据仅供对照。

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

以 #1643 为前置，复测使用同批类型与存储组合版。 在描述符补丁后应用，已含负零常量修正。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

<details>
<summary>验证步骤</summary>

解压 `words-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_tensor_bitcast.py test_kl3_elementwise_words.py -k "tensor_bitcast or sign_word_exact"
```

**验证依据**　[U39](../evidence/U39.json)、[U44](../evidence/U44.json)、[M171](../evidence/M171.json)　·　[分项记录](../results.csv)

**补丁顺序**　先应用 `F24.patch` → `rounding-after-1643.patch` → `U38-after-rounding.patch`，再应用 `words-after-U38.patch`。

[应用清单](../series/words.series)　·　[原稿对照顺序](../series/typed.series)　·　[其他基线与兼容关系](../compatibility.md)

- [words-after-U38.patch](../patches/words-after-U38.patch) SHA-256 `214bd28e9b416c2df49de03c5beef906c67473adebec2ea053bc9dcb64ba069b`

**前置补丁**

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [rounding-after-1643.patch](../patches/rounding-after-1643.patch) SHA-256 `3e487a2694d92eb011c89c35c16b4bc38308e68e442d578534dcb91733076011`
- [U38-after-rounding.patch](../patches/U38-after-rounding.patch) SHA-256 `46b358328fc88203e72f33728349e43aaf36c6f1dc1ce03207cabb15fd3f7615`

</details>

本补丁自带的 test_xpu_signed_constant.py 还需单列执行。在本树上 12 项均失败。
