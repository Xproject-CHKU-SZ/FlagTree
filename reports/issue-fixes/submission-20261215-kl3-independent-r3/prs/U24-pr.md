# [BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow

> 官方独立验证通过。公开 exp2 边界与溢出通过。同进程仅换位码，SiLU 20 轮中位 15.545 → 0.795 ms。 [逐 PR 回执](../evidence/pr-verification/U24/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　常用区间用 FP32 多项式，边界继续查表，正溢出返回正无穷。

**原因与影响**　`trigonometric.xpu`　公开设备函数在常用区间走软件双精度路径，正溢出分支返回零。正溢出结果错误，调用该函数的 SiLU 也变慢。

**历史对照**　589,848 个输入中的分类错误从 9,218 降至 0，有限值最大误差为 1 ULP。419 万元素 SiLU 交替测量 20 轮，中位耗时 15.576 → 0.795 ms。

这是公开设备库入口。#1248 的 cluster 路径另行处理。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 19 项组合回归，另在同一进程切换两版设备库计时

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U24-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_public_exp2.py
```

配对计时前，将 `FLAG_FILL_BASE_BC` 和 `FLAG_FILL_CANDIDATE_BC` 指向两版设备库，`FLAG_FILL_RESULT` 指向新的 JSON 文件，再执行 `python3 -m pytest -q test_silu_same_process.py`。

**验证依据**　[U24](../evidence/U24.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U24.patch`。

[应用清单](../series/U24.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U24.patch](../patches/U24.patch) SHA-256 `fcf40b45edda4fbabb41865a79239d622835c82988de6f484f8e9877d816a6ff`

</details>
