# [XPU] 跨列掩码读取错位

**错误定位**　`LoadStoreOpToLLVM.cpp`　全局跨列数据已紧密写入本地，读取却再次乘全局步幅。假谓词也可能触发搬运。

**影响**　读取错误槽位，无效位置覆盖原有回填值。

**修复建议**　保留全局步幅，本地按连续槽读取，搬运前逐项检查掩码。

**对照结果**　跨列、掩码归约与未知行距回归，独立补丁 221/221，D05 合并版 221/221。合并后扫描 28/28、归约 42/42。另测未知行距，原版 48/120，跨列修订 120/120。

关联 #1720、#1954，提交前核对重复范围。未将原故障镜像作为同套实卡对照。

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
