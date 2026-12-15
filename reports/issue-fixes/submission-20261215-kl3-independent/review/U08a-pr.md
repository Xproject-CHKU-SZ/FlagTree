# [XPU] 用输出指针追踪在线 Softmax 循环后的行索引

> PR 待复核，暂缓提交。离线探针 1/1。缺可采信完整套件。Anchor08 补丁哈希不符。待在线 Softmax 行索引设备回归。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U08a/receipt.json)

**修改**　从写回指针追踪行索引来源，使循环结果的偏移和基址采用同一布局。

**原因与影响**　`CoreTiling · tt.addptr`　循环结果丢失行索引来源，指针与偏移布局不同。编译在 tt.addptr 的布局检查处中止。

**原稿验证记录**　原版在 tt.addptr 报布局不一致。独立修订的原始 IR 通过 1/1，二维分母对照超差 0 项。

原始 IR 验证编译，二维变体验证数值。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · KL3 原始 IR 编译及 P800 二维分母对照

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U08a-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 reproduce.py
```

**验证依据**　[U08a](../evidence/U08a.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U08a.patch`。

[应用清单](../series/U08a.series)　·　[原稿对照顺序](../series/U08a.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U08a.patch](../patches/U08a.patch) SHA-256 `e7ac9be7e4946a8684b398bfcc9b4f77cd575d921ef6007a7d315980f3951479`

</details>
