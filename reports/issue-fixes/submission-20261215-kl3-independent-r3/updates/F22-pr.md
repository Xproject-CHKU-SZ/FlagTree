# [BACKEND] Check element types before folding XPU broadcast constants

> 官方独立验证通过。suite1 离线编译或 IR 1/1。无设备项。仅验证广播折叠和类型检查，沿用既有 PR #1641。 [独立回执](../evidence/pr-verification/F22/receipt.json)

关联 #1640。

**修改**　只折叠元素类型相同的常量，否则保留广播操作。

**原因与影响**　`Ops.cpp · BroadcastOp::fold`　折叠前未核对源常量和目标元素类型。f32 常量广播到向量时触发 resizeSplat 断言，在线 Softmax 编译中止。

**验证**　本次独立版广播回归 1/1 通过。复查同版本的原始和缩减 IR 回执，原版触发断言，改动后均通过分配和校验。

只验证编译器和 IR，不涉及设备数值。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 编译、IR 校验 · 无设备数值结论

<details>
<summary>验证步骤</summary>

只需 XPU 编译器。无需上卡。解压 `F22-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_broadcast_splat_fold.py
```

**验证依据**　[F22](../evidence/F22.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `F22.patch`。

[应用与实测顺序](../series/F22.series)　·　[其他基线与兼容关系](../compatibility.md)

- [F22.patch](../patches/F22.patch) SHA-256 `3eda26c7d16ea3d2822ec44fa8c82628ca6a4ccc513e3be5a679a82bf449dfea`

仅更新已有 PR #1641。

</details>
