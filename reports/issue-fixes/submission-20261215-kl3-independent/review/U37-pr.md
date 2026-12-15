# [XPU] 显式构造浮点常量时保留负零

> PR 待复核，暂缓提交。离线探针 4/4。缺可采信完整套件。KeySign 整体补丁哈希不等于分片。按 U33 → U37 复测正负零及类型。 下文的历史或组合数据仅作对照。 [独立回执](../evidence/pr-verification/U37/receipt.json)

**修改**　在 U33 保留 JIT 常量类型与浮点位型后，本补丁在构造标量时保留负零符号。

**原因与影响**　`semantic.py`　按数值为零的判断将负零构造成正零。JIT 缓存键还会合并 0.0 与 -0.0。显式负零的符号在算术前丢失。

**原稿验证记录**　同一网格反复传入正零和负零，原版 0/12，仅改常量 0/12，仅改缓存键 2/12，两者合用 12/12。

先修正 JIT 常量键，再保留浮点常量的符号。逐元素取负另测。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 组合补丁

<details>
<summary>验证步骤</summary>

解压 `U37-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_xpu_signed_constant.py
```

**验证依据**　[U37](../evidence/U37.json)　·　[分项记录](../results.csv)

**补丁顺序**　先应用 `U33.patch`，再应用 `U37.patch`。

[应用清单](../series/sign.series)　·　[原稿对照顺序](../series/sign.series)　·　[其他基线与兼容关系](../compatibility.md)

- [U37.patch](../patches/U37.patch) SHA-256 `59a656b69316a9da013b1a3bc79196d9ab10d4410e1b19ffec6323cf697d6cc6`

**前置补丁**

- [U33.patch](../patches/U33.patch) SHA-256 `40b7f60a84c3225ef9929ed952f8fd35ad5a877de3c750ee7ff3c1791ce5da55`

</details>
