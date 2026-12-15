# [XPU] 展开主机描述符并同步发射签名

> 关联 PR 待复核。声明树的主机描述符展开、真实发射、嵌套参数与写回 40/40。 前置 rounding 仅 60/108，自身通过，依赖未通过，暂缓提交。 [逐 PR 回执](../evidence/pr-verification/U38/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　在非 TLE 路径展开描述符，同步生成发射参数和越界填充。

**原因与影响**　`KL3Storage.cpp · backend/driver.py`　宿主描述符未拆成指针和布局参数，驱动实参与内核签名不同步。直接 load、store 及带步幅的边界访问失败。

**历史对照**　主机描述符的边界和单行复制测试 0/24 → 24/24。包含嵌套参数的整组为 40/40，累计构建 P72 为 40/40。

以 #1643 为前置，复测使用同批类型与存储组合版。 先应用舍入与掩码归约补丁。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>验证步骤</summary>

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

**验证依据**　[U38](../evidence/U38.json)　·　[分项记录](../results.csv)

**补丁顺序**　先应用 `F24.patch` → `rounding-after-1643.patch`，再应用 `U38-after-rounding.patch`。

[应用清单](../series/descriptors.series)　·　[原稿对照顺序](../series/typed.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U38-after-rounding.patch](../patches/U38-after-rounding.patch) SHA-256 `46b358328fc88203e72f33728349e43aaf36c6f1dc1ce03207cabb15fd3f7615`

**前置补丁**

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [rounding-after-1643.patch](../patches/rounding-after-1643.patch) SHA-256 `3e487a2694d92eb011c89c35c16b4bc38308e68e442d578534dcb91733076011`

</details>
