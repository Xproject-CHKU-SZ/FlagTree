# [XPU] 主机描述符直接读写未降层

> 关联 PR 通过。只需 F24。 F24 的 BF16 等设备专项 57/57，提供 CMake 上下文。 U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 [R3 回执](../evidence/dependencies/claims/U38/receipt.json)

**错误定位**　`KL3Storage.cpp · backend/driver.py`　宿主描述符未拆成指针和布局参数，驱动实参与内核签名不同步。

**影响**　直接 load、store 及带步幅的边界访问失败。

**修复建议**　在非 TLE 路径展开描述符，同步生成发射参数和越界填充。

**对照结果**　主机描述符的边界和单行复制测试 0/24 → 24/24。包含嵌套参数的整组为 40/40，累计构建 P72 为 40/40。

F24 后直接应用 U38，已验证短序列。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>复现步骤</summary>

解压 `U38-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_coverage.py
```

**验证依据**　[U38](../evidence/U38.json)　·　[分项记录](../results.csv)

</details>
