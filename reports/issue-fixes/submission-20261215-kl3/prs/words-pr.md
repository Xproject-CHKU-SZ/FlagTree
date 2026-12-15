# [XPU] 在类型提升前保留取负符号与等宽张量的位型

**修改**

- cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。
- 先检查使用链，对纯位搬运保留 16 位载荷和掩码。
- 同形、同布局、等位宽时规范化为 tt.bitcast。

**问题与影响**

- `semantic.py`　用正零减输入，在标量与向量路径得到不同的零符号。改变分块可能改变浮点输出的符号位。
- `KL3Elementwise.cpp`　将纯载荷链误判为需要提升到 FP32 的算术。16 位重解释失效，零和非有限值的位型可能改变。
- `KL3Elementwise.cpp`　导入的 arith.bitcast 未进入后端已支持的位转换路径。含 IEEE 乘法补偿的归一化 TTIR 编译失败。

**验证**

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

</details>
