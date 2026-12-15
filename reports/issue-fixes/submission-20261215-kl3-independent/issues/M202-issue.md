# [XPU] 解释器忽略显式向零舍入

> 问题与修订分开处理。关联 PR 待复核。解释器 21/21 只覆盖主机。按数值门槛保留设备写回及舍入对照。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/M202/receipt.json)

**错误定位**　`interpreter.py`　窄化时使用 NumPy 默认舍入，没有执行显式 RTZ。

**影响**　处于相邻表示值之间的输入被写成远离零的结果。

**修复建议**　只把绝对值增大的结果向零修正一档，分别处理溢出和非有限值。

**对照结果**　舍入、位模式和写回检查 14/21 → 21/21。

仅覆盖解释器，使用 TRITON_INTERPRET=1。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · 测试机 · Python 解释器

<details>
<summary>复现步骤</summary>

解压 `M202-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
TRITON_INTERPRET=1 python3 -m pytest -q test_interpreter_bits.py
```

**验证依据**　[M202](../evidence/M202.json)　·　[分项记录](../results.csv)

</details>
