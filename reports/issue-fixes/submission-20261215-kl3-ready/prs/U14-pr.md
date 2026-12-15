# [BACKEND] Stage dense BF16 global tiles through descriptor DMA in TLE kernels

**修改**　用描述符 DMA 暂存满足对齐条件的连续二维块。

**原因与影响**　`TritonToTritonXPUPass.cpp`　TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。Bias + GELU 读写时无法通过类型检查。

**历史对照**　两种形状的读写通过数 2/8 → 8/8，含编译检查的整组通过 19/19。

需先应用内核内张量描述符的转换补丁（U13.patch）。

FlagTree `c4133920e` · 2026-12-15 · P800 KL3 · 历史对照采用基线和 19 项组合版

## 依赖与验证

基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。验收顺序为 `U13.patch → U14.patch`。源码树为 `b23479bb243682143655f4e0e1c18d666010a2cc`。

先应用 `U13.patch`，本 PR 只提交 `U14.patch`。前置单独验证结果为 U13 通过 · 离线探针 1/1 · device 1/1。

U13 之后的 BF16 全局 I/O 与描述符边界 8/8。前置复制另列。

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U14-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

</details>
