# [BACKEND] XPU 展开主机描述符并同步发射签名

**修改**　在非 TLE 路径展开描述符，同步生成发射参数和越界填充。

**原因与影响**　`KL3Storage.cpp · backend/driver.py`　宿主描述符未拆成指针和布局参数，驱动实参与内核签名不同步。直接 load、store 及带步幅的边界访问失败。

**历史对照**　主机描述符的边界和单行复制测试 0/24 → 24/24。包含嵌套参数的整组为 40/40，历史累计构建 为 40/40。

以 F24 为前置，rounding 无需先合入。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 组合补丁

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `F24.patch → U38-after-rounding.patch`。源码树为 `a04cba8716a945912bc0f9ddfb5c3044ddd7e20e`。

本 PR 提交 `U38-after-rounding.patch`。只需 F24。

| 范围 | 实测结果 |
|---|---|
| 前置或配套 | F24 的 BF16 等设备专项 57/57，提供 CMake 上下文。 |
| 本 PR | U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 |
| 组合 | 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 |

文件名保留原适配片名称。追加 rounding 后与原声明顺序同树 bccdd5a0b0d4。旧树 40/40 未重复计入。

<details>
<summary>验证步骤</summary>

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

</details>
