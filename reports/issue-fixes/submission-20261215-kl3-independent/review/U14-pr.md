# [BACKEND] Stage dense BF16 global tiles through descriptor DMA in TLE kernels

> PR 待复核，暂缓提交。离线探针 4/4，suite1 离线编译或 IR 11/11。缺可采信完整套件。先应用 U13，待 BF16 全局输入输出、描述符边界和数值。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U14/receipt.json)

**修改**　用描述符 DMA 暂存满足对齐条件的连续二维块。

**原因与影响**　`TritonToTritonXPUPass.cpp`　TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。Bias + GELU 读写时无法通过类型检查。

**原稿验证记录**　两种形状的读写通过数 2/8 → 8/8，含编译检查的整组通过 19/19。

需先应用内核内张量描述符的转换补丁（U13.patch）。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U14-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

**验证依据**　[U14](../evidence/U14.json)　·　[分项记录](../results.csv)

**补丁顺序**　先应用 `U13.patch`，再应用 `U14.patch`。即使文本可单独应用，核内描述符转换仍依赖 U13。

[应用清单](../series/U14.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U14.patch](../patches/U14.patch) SHA-256 `e7bd62a3aee91165e2beaa95e941928e415724651694ea208241f12c2d01e268`

**前置补丁**

- [U13.patch](../patches/U13.patch) SHA-256 `04bba1b8a688b09249d09aa109cf5b923752712aaaddc8d0576995d5c421e24c`

</details>
