# [BACKEND] Preserve wraparound in P800 SDNN rank-1 loads

> 官方独立验证通过。离线降级 129/129，设备周期回绕、跨界扩宽与读写保护 102/102。 [逐 PR 回执](../evidence/pr-verification/F21/receipt.json) 下文旧版和组合数据仅供对照。

关联 #1458。

**修改**　转换前记录周期，按周期边界分段搬运。跨行时同步推进源和目标偏移。

**原因与影响**　`compiler.py · Rank1Wrap.cpp`　SDNN 转换丢失取模，跨行升精度还可能漏读。周期 17 时，第 18、19 项读入填充值，内核仍正常返回。

**历史对照**　周期 7、17、32 的错值数分别从 12、2、0 降至 0。输入和尾部哨兵未改变。组合套件通过 231/231。

厂商更新预编译包后仍需复核。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版与 19 项组合版

<details>
<summary>验证步骤</summary>

使用支持 XPU 的构建。解压 `F21-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_rank1_wrap.py test_rank1_wrap_lowering.py test_xpu_wrapped_widen.py
```

**验证依据**　[F21](../evidence/F21.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `F21.patch`。

[应用清单](../series/F21.series)　·　[原稿对照顺序](../series/combined19.series)　·　[其他基线与兼容关系](../compatibility.md)

- [F21.patch](../patches/F21.patch) SHA-256 `304750c940b2cb707bff0b4312f55536fdfd410fdeaf4bdc58b1eb936bb6ca69`

仅更新已有 PR #1465。

</details>
