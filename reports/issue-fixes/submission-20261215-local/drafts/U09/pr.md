**修改**　对 3 份 TTIR 交换分支并反转条件，逐项核对输出和保护区。

**原因**　切片后的两条分支曾生成不同布局。#1797 已修复，但缺少交换分支后的全网格测试（`scf.if · 测试覆盖`）。若问题复发，Add + LayerNorm 可能在合流时编译失败或写错结果。

作为 #1797 的回归测试，不更改编译器。

**验证**　两轮均通过原始 3/3、交换 3/3。只补测试。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 独立测试

<details>
<summary>在 P800 上复测</summary>

每例运行完整 2048 × 2048 网格，与同输入 P800 eager FP32、CPU FP32 分别比较，atol 和 rtol 均为 0.0003。

解压 `U09-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_sliced_layer_norm_branches.py
```

</details>
