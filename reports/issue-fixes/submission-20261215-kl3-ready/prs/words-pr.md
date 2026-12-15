# [BACKEND] XPU 在类型提升前保留取负符号与等宽张量的位型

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

在 F24 与 U38 之后应用 words，再加 JIT 增量。已含 U37 的负零常量修正。交换末两片也到达相同终点，只计一次实卡回执。

FlagTree `c4133920e` · 2026-12-15 · KL3 编译检查和 P800 设备回归分别计分

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `F24.patch → U38-after-rounding.patch → words-after-U38.patch → jit-after-typed.patch`。源码树为 `bd35dd6fb9c32aa9b2519c3d399b0855fdcf5d54`。

本 PR 提交 `words-after-U38.patch`。F24 → U38-after-rounding，正负零另需 jit-after-typed。

| 范围 | 实测结果 |
|---|---|
| 前置或配套 | U38 短序列 40/40。加 words 后正负零 0/12。 |
| 本 PR | words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 |
| 组合 | 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 |

jit-after-typed 的 5 段文件差异与 U33 对应文件逐字节一致，省去与 U38 冲突的 driver.py。实卡 jit.py 为 91d2a98f2ab4043c1a7cb7d6474d9d8ac16c8ca7e33dbd835da92f85c79600cb。勿再叠加完整 U33 或 U37。

<details>
<summary>验证步骤</summary>

解压 `words-r3-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_elementwise_words.py test_xpu_signed_constant.py test_xpu_tensor_bitcast.py test_reinterpret.py
```

</details>
