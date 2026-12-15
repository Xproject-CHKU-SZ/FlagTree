# FlagTree · P800 KL3 提交清单

[离线浏览与复制正文](index.html) · [U26h / U26i 单项指南](U26h.md) · [补丁与验证明细](pr-patches.csv) · [标题、去向与附件](screening.csv) · [逐 PR 验证](evidence/pr-verification.csv) · [本次实卡结果](results.csv) · [校验清单](SHA256SUMS)

基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。本批共有 44 份 PR 和 66 份 Issue 稿，按已验收的依赖分别提交。41 份 PR 含设备回归，F22、M168、M189 仅有主机、构建或离线检查。此批没有对外发布，已有编号来自本地记录。

~~~mermaid
flowchart LR
  I["66 份 Issue"] --> I1["59 份新建"]
  I --> I2["7 份更新"]
  P["44 份 PR"] --> P1["39 份新建"]
  P --> P2["5 份更新"]
~~~

## 提交方式

1. 先看下表的目标和补丁顺序。Markdown 首行去掉 `# ` 用作标题，余下内容为正文。已有编号只更新原条目。Issue 的复现材料见 [附件清单](screening.csv)。
2. 每组从基线单独建立分支。`series` 列出复验树所需的完整顺序。PR 只提交“自身补丁”列所列改动，配套补丁另行处理。不要把所有补丁顺次合入同一个分支。
3. 检查包内 `sha256sum -c SHA256SUMS`。对照 `pr-patches.csv` 中的应用树、运行库和回执哈希。历史主机、设备结果按原范围复用。本次新增实卡回归只覆盖 U26h 与 U26i，原始回执留在本地。

## 需要协调的改动

- **U26h / U26i** 共用一份 Issue 和 PR。直接从基线使用整合补丁，已有 U26e 时改用[增量顺序](series/U26h-after-U26e.series)。两种方式都追加 [U26h-test.patch](patches/U26h-test.patch)。[逐例结果](validation/cases.csv)与[编译器树和带测试树](validation/patches.json)分列。
- **M174 / M194** 可交换顺序，raw 结果共用一份 3/3。已有 U05 的适配版本未沿用本次结果。**M198** 先合入 M128。另有[四片对照](series/row-values.series)。
- **sdnn / M188 / U38** 在已有 F24 时，M188 可走[三片顺序](series/r3-obj.series)。M188 最短顺序使用独立行片。U38 只依赖 F24，文件名里的 rounding 不代表前置。
- **rounding** 的[行统计分支](series/r3-rows.series)与[负零分支](series/r3-sign.series)各有失败项，只采用完整组合。**words** 的[三片对照](series/short-words.series)缺少正负零缓存键修订，需要再加 `jit-after-typed.patch`。该组合不叠加完整 U33、U37。
- **D03 / U33** 含相同网格修订。**D05** 完整补丁已含 M175 和逐项读等改动。重叠的实现应择一，测试不能重复计数。列表中的通过仅针对指定组合，不保证任意叠加后通过。
- **M158** 只提交 Issue。池化附件的路径已脱敏，校验值按脱敏副本重算。原始模型输入和历史运行库未分发。M159 仍缺独立反例，F28 属于厂商提案，均不进入 FlagTree 队列。

## PR 与关联 Issue

前九行对应原待复核组。单片失败和依赖条件见各 PR 正文及 CSV。表中树是实测编译器树。

| 组 | PR 去向 | 关联 Issue | 自身补丁 | 顺序与实测树 |
|---|---|---|---|---|
| U26h | [新 PR](prs/U26h-pr.md) | [U26h](issues/U26h-issue.md) | [U26h-integrated.patch](patches/U26h-integrated.patch) + [U26h-test.patch](patches/U26h-test.patch) | [`4b16e17dab15`](series/U26h.series) |
| M174 | [新 PR](prs/M174-pr.md) | [M174](issues/M174-issue.md)、[M192](issues/M192-issue.md)、[M193](issues/M193-issue.md) | [M174.patch](patches/M174.patch) | [`7e8238eb2826`](series/math-reverse.series) |
| M194 | [新 PR](prs/M194-pr.md) | [M194](issues/M194-issue.md) | [M194.patch](patches/M194.patch) | [`7e8238eb2826`](series/math-raw.series) |
| M198 | [新 PR](prs/M198-pr.md) | [M198](issues/M198-issue.md) | [M198.patch](patches/M198.patch) | [`69b1ca5590bc`](series/dep198-M128.series) |
| sdnn | [新 PR](prs/sdnn-pr.md) | [M176](issues/M176-issue.md)、[M179](issues/M179-issue.md)、[M190](issues/M190-issue.md)、[U06](issues/U06-issue.md)、[U29c](issues/U29c-issue.md) | [rows-after-1643.patch](patches/rows-after-1643.patch) | [`58197745e7fd`](series/rows-after-1643.series) |
| M188 | [新 PR](prs/M188-pr.md) | [M188](issues/M188-issue.md) | [M188.patch](patches/M188.patch) | [`92e9ddd8d5e4`](series/r3-obj2.series) |
| U38 | [新 PR](prs/U38-pr.md) | [U38](issues/U38-issue.md) | [U38-after-rounding.patch](patches/U38-after-rounding.patch) | [`a04cba8716a9`](series/short-U38.series) |
| rounding | [新 PR](prs/rounding-pr.md) | [M172](issues/M172-issue.md)、[M173](issues/M173-issue.md)、[M180](issues/M180-issue.md)、[U40](issues/U40-issue.md)、[U42](issues/U42-issue.md) | [rounding-after-1643.patch](patches/rounding-after-1643.patch) | [`7f0466a64bce`](series/r3-full.series) |
| words | [新 PR](prs/words-pr.md) | [M171](issues/M171-issue.md)、[U39](issues/U39-issue.md)、[U44](issues/U44-issue.md) | [words-after-U38.patch](patches/words-after-U38.patch) | [`bd35dd6fb9c3`](series/short-words-jit.series) |
| D03 | [新 PR](prs/D03-pr.md) | [D03](issues/D03-issue.md) | [D03.patch](patches/D03.patch) | [`95c4f5ab9b41`](series/D03.series) |
| D05 | [新 PR](prs/D05-pr.md) | [#1962](updates/D05-issue.md) | [D05-full.patch](patches/D05-full.patch) | [`0a5a79456906`](series/D05-single-bundle.series) |
| F17 | [新 PR](prs/F17-pr.md) | [#1248](updates/F17-issue.md) | [F17.patch](patches/F17.patch) | [`5602fe86d1fe`](series/F17.series) |
| F21 | [更新原 PR#1465](updates/F21-pr.md) | [#1458](updates/F21-issue.md) | [F21.patch](patches/F21.patch) | [`c18e85d0be4e`](series/F21.series) |
| F22 | [更新原 PR#1641](updates/F22-pr.md) | [#1640](updates/F22-issue.md) | [F22.patch](patches/F22.patch) | [`ca04c698bd11`](series/F22.series) |
| F24 | [更新原 PR#1643](updates/F24-pr.md) | [#1642](updates/F24-issue.md) | [F24.patch](patches/F24.patch) | [`66d09722e55e`](series/F24.series) |
| M09 | [新 PR](prs/M09-pr.md) | [M09](issues/M09-issue.md) | [M09.patch](patches/M09.patch) | [`09285a89a95a`](series/M09.series) |
| M124 | [新 PR](prs/M124-pr.md) | [M124](issues/M124-issue.md) | [M124.patch](patches/M124.patch) | [`7c61977a3598`](series/M124.series) |
| M128 | [新 PR](prs/M128-pr.md) | [M128](issues/M128-issue.md) | [M128.patch](patches/M128.patch) | [`d2bb3e6be229`](series/M128.series) |
| M139 | [新 PR](prs/M139-pr.md) | [M139](issues/M139-issue.md) | [M139.patch](patches/M139.patch) | [`7471501740a6`](series/M139.series) |
| M168 | [新 PR](prs/M168-pr.md) | [M168](issues/M168-issue.md) | [M168.patch](patches/M168.patch) | [`2dcfbf2e12d2`](series/M168.series) |
| M175 | [新 PR](prs/M175-pr.md) | [M175](issues/M175-issue.md) | [M175.patch](patches/M175.patch) → [M175-test.patch](patches/M175-test.patch) | [`6c93b1bb78a0`](series/M175-with-test.series) |
| M189 | [新 PR](prs/M189-pr.md) | [M189](issues/M189-issue.md) | [M189.patch](patches/M189.patch) | [`c5426a1b20a8`](series/M189.series) |
| M197 | [新 PR](prs/M197-pr.md) | [M197](issues/M197-issue.md) | [M197.patch](patches/M197.patch) | [`de4e971f98dc`](series/M197.series) |
| M202 | [新 PR](prs/M202-pr.md) | [M202](issues/M202-issue.md)、[M203](issues/M203-issue.md) | [M202.patch](patches/M202.patch) | [`756e1e350d3a`](series/M202.series) |
| M68 | [新 PR](prs/M68-pr.md) | [M68](issues/M68-issue.md) | [M68.patch](patches/M68.patch) | [`6b70eecdf453`](series/M68.series) |
| N01 | [更新原 PR#1646](updates/N01-pr.md) | [#1645](updates/N01-issue.md) | [N01.patch](patches/N01.patch) | [`43d1f992e4a6`](series/N01.series) |
| U05 | [新 PR](prs/U05-pr.md) | [U05](issues/U05-issue.md) | [U05.patch](patches/U05.patch) | [`6806d3065137`](series/U05.series) |
| U07 | [更新原 PR#1652](updates/U07-pr.md) | [#1651](updates/U07-issue.md) | [U07.patch](patches/U07.patch) | [`7b4db77db88f`](series/U07.series) |
| U08a | [新 PR](prs/U08a-pr.md) | [U08a](issues/U08a-issue.md) | [U08a.patch](patches/U08a.patch) | [`3bd8a9addb3f`](series/U08a.series) |
| U09 | [新 PR](prs/U09-pr.md) | 仅 PR，关联 PR #1797 | [U09.patch](patches/U09.patch) | [`1c3a3ebc100e`](series/U09.series) |
| U12 | [新 PR](prs/U12-pr.md) | [U12](issues/U12-issue.md) | [U12.patch](patches/U12.patch) | [`6c9bb3697853`](series/U12.series) |
| U13 | [新 PR](prs/U13-pr.md) | [U13](issues/U13-issue.md) | [U13.patch](patches/U13.patch) | [`25d142afb641`](series/U13.series) |
| U14 | [新 PR](prs/U14-pr.md) | [U14](issues/U14-issue.md) | [U14.patch](patches/U14.patch) | [`b23479bb2436`](series/U14.series) |
| U16 | [新 PR](prs/U16-pr.md) | 仅 PR，关联 Issue #1111 | [U16.patch](patches/U16.patch) | [`6fc9a006e88a`](series/U16.series) |
| U19 | [新 PR](prs/U19-pr.md) | [U19](issues/U19-issue.md) | [U19.patch](patches/U19.patch) | [`d49b4b500871`](series/U19.series) |
| U20 | [新 PR](prs/U20-pr.md) | [U20](issues/U20-issue.md) | [U20.patch](patches/U20.patch) | [`82ea5f44c8c0`](series/U20.series) |
| U24 | [新 PR](prs/U24-pr.md) | [U24](issues/U24-issue.md) | [U24.patch](patches/U24.patch) | [`c666b0e775d3`](series/U24.series) |
| U26b | [新 PR](prs/U26b-pr.md) | [U26b](issues/U26b-issue.md) | [U26b.patch](patches/U26b.patch) | [`770200154261`](series/U26b.series) |
| U26c | [新 PR](prs/U26c-pr.md) | [U26c](issues/U26c-issue.md) | [U26c.patch](patches/U26c.patch) | [`e143f8e08aa9`](series/U26c.series) |
| U26e | [新 PR](prs/U26e-pr.md) | [U26e](issues/U26e-issue.md) | [U26e.patch](patches/U26e.patch) | [`143f9c8e1802`](series/U26e.series) |
| U27a | [新 PR](prs/U27a-pr.md) | [U27a](issues/U27a-issue.md) | [U27a.patch](patches/U27a.patch) | [`5de3bfa57933`](series/U27a.series) |
| U33 | [新 PR](prs/U33-pr.md) | [U33](issues/U33-issue.md)、[U34](issues/U34-issue.md)、[U35](issues/U35-issue.md)、[U36](issues/U36-issue.md) | [U33.patch](patches/U33.patch) | [`307342cee8ef`](series/U33.series) |
| U37 | [新 PR](prs/U37-pr.md) | [U37](issues/U37-issue.md) | [U37.patch](patches/U37.patch) | [`4b71545f43e6`](series/sign.series) |
| loops | [新 PR](prs/loops-pr.md) | [M103](issues/M103-issue.md)、[M119](issues/M119-issue.md)、[M135](issues/M135-issue.md)、[M140](issues/M140-issue.md)、[M141](issues/M141-issue.md)、[M169](issues/M169-issue.md)、[M31](issues/M31-issue.md)、[M32](issues/M32-issue.md) | [loops.patch](patches/loops.patch) | [`8a7060d5b709`](series/loops.series) |

## 单独提交的 Issue

- [M158](issues/M158-issue.md) [XPU] MiniLM 掩码双归约在 XBLOCK=128 时返回错误分子和计数

## 已有条目

- [更新Issue #1962](updates/D05-issue.md) [XPU] 补充 #1962 示例运行后的 8×8 窗口外写入
- [更新Issue #1248](updates/F17-issue.md) [XPU] 补充 #1248 的 FP32 exp2 底数错误复现
- [更新Issue #1458](updates/F21-issue.md) [XPU] P800 SDNN 一维读取丢失取模，跨周期后读错数据
- [更新PR #1465](updates/F21-pr.md) [BACKEND] Preserve wraparound in P800 SDNN rank-1 loads
- [更新Issue #1640](updates/F22-issue.md) [XPU] 广播常量折叠时元素类型不匹配，导致在线 Softmax 编译中止
- [更新PR #1641](updates/F22-pr.md) [BACKEND] Check element types before folding XPU broadcast constants
- [更新Issue #1642](updates/F24-issue.md) [XPU] P800 转换 BF16 时中点舍入错误，NaN 可能变成无穷
- [更新PR #1643](updates/F24-pr.md) [BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores
- [更新Issue #1645](updates/N01-issue.md) [XPU] KL3 计算 exp 时逐通道提取数据，拖慢 Add + Softmax
- [更新PR #1646](updates/N01-pr.md) [BACKEND] Reduce lane extracts in KL3 FP32 vector exp
- [更新Issue #1651](updates/U07-issue.md) [XPU] P800 SDNN 缺少 tt.silu 查表函数，SiLU 首次编译失败
- [更新PR #1652](updates/U07-pr.md) [BACKEND] Fix SDNN SiLU table lookup and wide-input accuracy
