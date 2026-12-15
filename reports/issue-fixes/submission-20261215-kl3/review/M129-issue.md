# [XPU] 有填充的投影输入被当成连续搬运

**错误定位**　`LoadStoreOpToLLVM.cpp`　仅凭连续提示合并读取，没有核实跨行实际地址。

**影响**　带填充的投影和 RMS 读取可能越过有效地址范围。

**修复建议**　逐项核对全局和本地地址关系，无法证明连续时按实际地址读。

**对照结果**　跨列、掩码归约与未知行距回归，独立补丁 221/221，D05 合并版 221/221。合并后扫描 28/28、归约 42/42。另测未知行距，原版 48/120，跨列修订 120/120。

未知行距回归覆盖同类访问模式，原模型全图仍需另测。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 独立跨列补丁及 D05 兼容组合

<details>
<summary>复现步骤</summary>

解压 `M128-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
# 使用修订版 XPU 构建
python3 -m pytest -q test_dma_unknown_row_pitch.py test_gm_masked_reduction.py test_predicate_dma.py
```

</details>
