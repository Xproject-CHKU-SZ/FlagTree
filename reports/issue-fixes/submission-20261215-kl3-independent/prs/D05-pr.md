# [XPU] 限制窄块搬运并在前缀扫描中保留周期性掩码

> 官方独立验证通过。构建、加载，套件见实卡栏。expanded 28/28，moments 42/42，neutral 18/18，tile 1/1。完整单补丁自含 M175、逐项读与展开修订。只采用 D05Region 的四组测试，跨列叠加结果另计。 [独立回执](../evidence/pr-verification/D05/receipt.json)

复用 #1962 的示例，仅处理编译成功后的写回范围和独立扫描反例。已有 #1954 时只应用剩余增量。

**修改**　按逻辑切片限制搬运并跨迭代传递前缀。对含取余条件的掩码保留逐项判断，配合 #1954 跳过无效读取。多结果尾块归约由配套改动 M175 修正。展开时同步常量类型、限制分支内替换范围，保留不可切分的整段搬运。

**原因与影响**　`LoadStoreOpToLLVM.cpp · Legalize.cpp · Mask.cpp · UnrollControl.cpp`　搬运按静态列数分工，实际切片更窄。跨切片扫描未传递前缀，掩码转换又把带孔条件简化成连续长度。保留周期掩码后，部分归约循环又在展开时出现常量类型和分支引用错误。8×8 块右侧被多写，屏蔽值进入前缀，原地扫描还会改写应保持不变的位置。

**验证**　4 个 8×8 用例的越界写入均从 192 项降至 0。窄块与扫描通过数为原版 3/28、只加 M175 仍为 3/28、修正搬运和前缀后为 16/28，补齐逐项读和周期掩码后为 28/28。循环展开修订使空核测试由 15/18 提高到 18/18，尾块归约保持 42/42。

原帖报告二维掩码的类型错误。本次用其示例核查成功编译后的写回范围，带孔扫描为独立扩展。未据此关闭原编译问题。完整包已包含 M175、#1954 的逐项读和循环展开修订。另测跨列与掩码搬运，补循环展开前为 22/74。叠加循环和跨列修订后，同一子集为 74/74，含扩展行距共 221/221。

[FlagTree c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · 2026-12-15 · P800 KL3 · 官方原版、两项独立改动和完整组合

<details>
<summary>验证步骤</summary>

解压 `D05-repro.zip`，在解压目录执行。各版本使用独立缓存。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_expanded.py test_tile.py
python3 -m pytest -q test_d05_moments.py
python3 -m pytest -q test_xpu_masked_moments_and_rows.py -k empty_cores_are_neutral
```

另行核验跨列组合时，解压 `M128-repro.zip`，在加入跨列修订的构建上运行。

```bash
export TRITON_CACHE_DIR="$(mktemp -d)"
python3 -m pytest -q test_predicate_dma.py test_gm_masked_reduction.py test_dma_unknown_row_pitch.py
```

**验证依据**　[D05](../evidence/D05.json)　·　[分项记录](../results.csv)

**补丁顺序**　从 c4133920e 应用 `D05-full.patch`。完整补丁含 M175 和 #1954 对应改动。已有 M175 及其单测时选 `D05-after-M175-test.patch`。

[应用与实测顺序](../series/D05-single-bundle.series)　·　[其他基线与兼容关系](../compatibility.md)

- [D05-full.patch](../patches/D05-full.patch) SHA-256 `b155fd6405ce731206d876cb6126c4c48faa637cab848f26f19a7b8d1ec6b080`

**可选增量，按已有版本择一**

- [D05-after-M175-test.patch](../patches/D05-after-M175-test.patch) SHA-256 `47e47f86b559e88d6ce8696303a53622ea8215ce583e9f9fa23003ced34fb9ec`
- [D05-after-1954.patch](../patches/D05-after-1954.patch) SHA-256 `fcafaeee11249ae029977d69e79ee74c93367cc4846192e7ee6a564a2078c148`

</details>
