# [TEST] Cover both branch orders in sliced XPU Add + LayerNorm

> PR 待复核，暂缓提交。离线探针 6/6。缺可采信完整套件。旧 6/6 使用裸基线运行树，未满足打补丁后独立运行树条件。待两种分支顺序数值。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U09/receipt.json)

补充 #1797 的回归测试。

**修改**　对 3 份 TTIR 交换分支并反转条件，逐项核对输出和保护区。

**原因与影响**　`scf.if · 测试覆盖`　切片后的两条分支曾生成不同布局。#1797 已修复，但缺少交换分支后的全网格测试。若问题复发，Add + LayerNorm 可能在合流时编译失败或写错结果。

**原稿验证记录**　原版 3 份 TTIR 及其交换分支的 3 份对照均通过。独立测试补丁在原版运行库上通过 6/6。

作为 #1797 的回归测试，不更改编译器。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 只增加测试

<details>
<summary>验证步骤</summary>

每例运行完整 2048 × 2048 网格，与同输入 P800 eager FP32、CPU FP32 分别比较，atol 和 rtol 均为 0.0003。

解压 `U09-repro.zip` 后，在相应版本的 XPU 环境中运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_sliced_layer_norm_branches.py
```

**验证依据**　[U09](../evidence/U09.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U09.patch`。

[应用清单](../series/U09.series)　·　[原稿对照顺序](../series/U09.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U09.patch](../patches/U09.patch) SHA-256 `35d750d6fa5eec6dc4d7beeeed19fa2f43962c896a0ecde8397a81346055219b`

</details>
