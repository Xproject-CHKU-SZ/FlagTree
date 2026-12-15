# [XPU] 尾块 Welford 在有效宽度 257 时误计 258 个样本

> 官方独立验证通过。实现和测试两片均在树内。初次缺 test_mixed，未收集用例。补齐附件后归约 42/42、空核 18/18。 [逐 PR 回执](../evidence/pr-verification/M175/receipt.json) 下文旧版和组合数据仅供对照。

**错误定位**　`Mask.cpp · runOnOperation()，原版第 981 行附近`　按首个元素决定整段是否执行，跳过了空核应参与的归约合并。

**影响**　有效宽度 257 被计为 258，均值、方差和归一化输出随之偏移。

**修复建议**　保留归约维度的逐元素掩码和空核零计数，继续保护无效行。

**对照结果**　宽度 257，固定种子 463。切片 0/18 → 18/18，跨精度 12/24 → 24/24。错误计数 759 → 0。对同一批实际操作数，输出相对设备 eager FP32 和 CPU FP64 的超差均为 0。另测 18 组空核，原版通过 3 组，单加此修订后全部通过。

FP32、FP16、BF16 输入均写回 FP32。仅加窄块与前缀扫描修订时，归约输出与原版逐位相同。与 #1962 示例的窄块写回分开处理。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · M175 独立补丁

<details>
<summary>复现步骤</summary>

解压 `M175-repro.zip`，复用同一批实际操作数。诊断会保存计数、输出及哨兵差异到 `extra.json`。原版的失败是预期结果。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_d05_moments.py
```

另解压 `empty-cores-repro.zip`，在对应目录运行独立空核测试。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

**验证依据**　[M175](../evidence/M175.json)　·　[分项记录](../results.csv)

</details>
