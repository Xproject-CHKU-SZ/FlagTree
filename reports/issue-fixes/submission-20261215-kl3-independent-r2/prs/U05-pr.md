# [BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs

> 官方独立验证通过。独立 tanh 饱和、非有限值和符号零回归 4/4。 [逐 PR 回执](../evidence/pr-verification/U05/receipt.json) 下文旧版和组合数据仅供对照。

**修改**　饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。

**原因与影响**　`trigonometric.xpu`　指数商在饱和区溢出，在零附近相减又损失精度。大输入可能返回 NaN，极小值和负零可能丢失。

**历史对照**　普通与 TLE 的标量、向量用例 0/4 → 4/4。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U05-repro.zip` 后运行以下命令。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_kl3_tanh_saturation.py
```

**验证依据**　[U05](../evidence/U05.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U05.patch`。

[应用清单](../series/U05.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U05.patch](../patches/U05.patch) SHA-256 `fa459e66cd4200bd4b25c8bf4e78caf52ec84d185138c86c87ae1514342a7ad1`

</details>
