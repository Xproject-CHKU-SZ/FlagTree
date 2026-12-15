# [XPU TLE] BF16 Bias + GELU 使用普通全局指针时在类型转换阶段失败

> 问题与修订分开处理。关联 PR 待复核。先应用 U13，待 BF16 全局输入输出、描述符边界和数值。 下文历史数据按原运行版本理解。 [独立回执](../evidence/pr-verification/U14/receipt.json)

**错误定位**　`TritonToTritonXPUPass.cpp`　TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。

**影响**　Bias + GELU 读写时无法通过类型检查。

**修复建议**　用描述符 DMA 暂存满足对齐条件的连续二维块。

**对照结果**　两种形状的读写通过数 2/8 → 8/8，含编译检查的整组通过 19/19。

需先应用内核内张量描述符的转换补丁（U13.patch）。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>复现步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U14-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

**验证依据**　[U14](../evidence/U14.json)　·　[分项记录](../results.csv)

</details>
