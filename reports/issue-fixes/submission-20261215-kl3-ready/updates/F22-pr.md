# [BACKEND] Check element types before folding XPU broadcast constants

关联 #1640。

**修改**　只折叠元素类型相同的常量，否则保留广播操作。

**原因与影响**　`Ops.cpp · BroadcastOp::fold`　折叠前未核对源常量和目标元素类型。f32 常量广播到向量时触发 resizeSplat 断言，在线 Softmax 编译中止。

**验证**　本次独立版广播回归 1/1 通过。复查同版本的原始和缩减 IR 回执，原版触发断言，改动后均通过分配和校验。

只验证编译器和 IR，不涉及设备数值。

FlagTree `c4133920e` · 2026-12-15 · KL3 编译、IR 校验 · 无设备数值结论

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `F22.patch`。源码树为 `ca04c698bd116e626cb37fde1db8b705267f55f7`。

仅验证广播折叠和类型检查，沿用既有 PR #1641。

仅执行主机或离线验证。suite1 离线编译或 IR 1/1。

<details>
<summary>验证步骤</summary>

只需 XPU 编译器。无需上卡。解压 `F22-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_broadcast_splat_fold.py
```

</details>
