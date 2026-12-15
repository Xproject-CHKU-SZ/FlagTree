# [TEST] Cover both branch orders in sliced XPU Add + LayerNorm

补充 #1797 的回归测试。

**修改**　对 3 份 TTIR 交换分支并反转条件，逐项核对输出和保护区。

**原因与影响**　`scf.if · 测试覆盖`　切片后的两条分支曾生成不同布局。#1797 已修复，但缺少交换分支后的全网格测试。若问题复发，Add + LayerNorm 可能在合流时编译失败或写错结果。

**历史对照**　原版 3 份 TTIR 及其交换分支的 3 份对照均通过。独立测试补丁在原版运行库上通过 6/6。

作为 #1797 的回归测试，不更改编译器。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 只增加测试

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U09.patch`。源码树为 `1c3a3ebc100e6d38bfdd6bd7fa93ea81931e99bd`。

补丁树上两种分支顺序及三组原图共 6/6。未采用裸基线回执。

<details>
<summary>验证步骤</summary>

每例运行完整 2048 × 2048 网格，与同输入 P800 eager FP32、CPU FP32 分别比较，atol 和 rtol 均为 0.0003。

解压 `U09-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sliced_layer_norm_branches.py
```

</details>
