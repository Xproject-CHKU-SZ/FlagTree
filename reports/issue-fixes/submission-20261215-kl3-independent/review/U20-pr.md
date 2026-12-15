# [LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial

> PR 待复核，暂缓提交。离线探针 1/1。缺可采信完整套件。待教程前向中心化、统计量及输出的独立设备对照。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U20/receipt.json)

**修改**　每行先减去首元素，再算均值和方差。保存均值时加回偏移。

**原因与影响**　`05-layer-norm.py`　教程前向直接累加带大偏置的 FP32 输入。均值误差传入方差，归一化结果超差。

**原稿验证记录**　相同的 524,288 个元素与 CPU FP64 比较，恒等仿射超差 191 → 0，随机仿射均为 0。恒等仿射最大绝对误差 3.45×10⁻⁴ → 1.24×10⁻⁶。

只测教程前向。原生 XDNN 的分块 Welford 单独评估。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 同一构建中对照教程原式与中心化前向

<details>
<summary>验证步骤</summary>

在 KL3 环境中使用待测 XPU 构建，解压 `U20-repro.zip` 后运行以下命令。将 `FLAGTREE_SRC` 指向待测源码根目录。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python extract_forward.py "$FLAGTREE_SRC/python/tutorials/05-layer-norm.py" --out tutorial.py
python3 repro.py
```

**验证依据**　[U20](../evidence/U20.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `U20.patch`。

[应用清单](../series/U20.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U20.patch](../patches/U20.patch) SHA-256 `53a2359dff9ac613f2f86733e9efc1d0f7b122d8f05ea0f8ee04008a8cf286f0`

</details>
