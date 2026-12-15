**修改**　先应用 U13，再用描述符 DMA 暂存满足对齐条件的连续二维块。

**原因**　TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16（`TritonToTritonXPUPass.cpp`）。Bias + GELU 读写时无法通过类型检查。

依赖 U13，不能单独应用。

**验证**　两种形状的读写 2/8 → 8/8，另有 11 项编译检查通过。

P800 KL3 · [FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 原版与 19 项组合版对照

<details>
<summary>在 P800 上复现</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U14-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python -m pytest -q test_bf16_tle_global_boundary.py test_tle_bf16_staging_ir.py
```

</details>
