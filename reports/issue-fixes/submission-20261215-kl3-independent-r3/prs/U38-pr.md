# [XPU] 展开主机描述符并同步发射签名

> 关联 PR 通过。只需 F24。 F24 的 BF16 等设备专项 57/57，提供 CMake 上下文。 U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 [R3 回执](../evidence/dependencies/claims/U38/receipt.json)
| 验收项 | 核对记录 |
|---|---|
| 最小前置与配套 | 只需 F24 |
| 前置结果 | F24 的 BF16 等设备专项 57/57，提供 CMake 上下文。 |
| 本片贡献 | U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 |
| 组合结果 | 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 |

从官方基线 `c4133920e` 按 [F24 → U38-after-rounding](../series/short-U38.series) 应用。目标树 `a04cba8716a945912bc0f9ddfb5c3044ddd7e20e`。

文件名保留原适配片名称。追加 rounding 后与原声明顺序同树 bccdd5a0b0d4。旧树 40/40 未重复计入。

**实测与对照**　[r3u38-coverage](../evidence/dependencies/r3u38-coverage/receipt.json) · [U38-device](../evidence/closeout/next/U38-device/receipt.json) · [order.json](../evidence/dependencies/order.json) · [U38](../evidence/pr-verification/U38/receipt.json)


**修改**　在非 TLE 路径展开描述符，同步生成发射参数和越界填充。

**原因与影响**　`KL3Storage.cpp · backend/driver.py`　宿主描述符未拆成指针和布局参数，驱动实参与内核签名不同步。直接 load、store 及带步幅的边界访问失败。

**历史对照**　主机描述符的边界和单行复制测试 0/24 → 24/24。包含嵌套参数的整组为 40/40，累计构建 P72 为 40/40。

以 F24 为前置，rounding 无需先合入。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>验证步骤</summary>

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

**验证依据**　[U38](../evidence/U38.json)　·　[分项记录](../results.csv)

**验收顺序与 SHA-256**　自身补丁为 `U38-after-rounding.patch`。

- [F24.patch](../patches/F24.patch) SHA-256 `4334997c6788c2cfc98326099ef30d5e278a38a97c7170a1abe10145538bf72e`
- [U38-after-rounding.patch](../patches/U38-after-rounding.patch) SHA-256 `46b358328fc88203e72f33728349e43aaf36c6f1dc1ce03207cabb15fd3f7615`

</details>
