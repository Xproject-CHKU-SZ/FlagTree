# PR 与补丁对照

以 `c4133920ea8851ec60f756f3c8b2a75425b7c778` 为起点。每行独立选择，先处理前置项，再应用该行 PR 补丁。外部编号沿用本地存档。如已有部分提交，先看[兼容表](compatibility.md)。已发布和暂缓材料单列。

“复测组合”是用于核对结果的构建名。组合中的其他改动无需并入本 PR。具体通过范围及未通过项见各稿件。

## 新 PR

| 主题 | 先应用 | 本 PR 补丁 | 复测组合 |
|---|---|---|---|
| [M175](prs/M175-pr.md) | 无 | [M175.patch](patches/M175.patch) → [M175-test.patch](patches/M175-test.patch) | `M175` |
| [D05](prs/D05-pr.md) | 无 | [D05-full.patch](patches/D05-full.patch) | `D05-single-bundle` |
| [M124](prs/M124-pr.md) | 无 | [M124.patch](patches/M124.patch) | `M124` |
| [U06、U29c、M176、M179、M190](prs/sdnn-pr.md) | 无 | [U06-U29c.patch](patches/U06-U29c.patch) | [rows-after-1643](series/rows-after-1643.series) |
| [U08a](prs/U08a-pr.md) | 无 | [U08a.patch](patches/U08a.patch) | `U08a` |
| [U19](prs/U19-pr.md) | 无 | [U19.patch](patches/U19.patch) | `U19` |
| [U20](prs/U20-pr.md) | 无 | [U20.patch](patches/U20.patch) | [combined19](series/combined19.series) |
| [U37](prs/U37-pr.md) | [U33.patch](patches/U33.patch) | [U37.patch](patches/U37.patch) | [sign](series/sign.series) |
| [D03](prs/D03-pr.md) | 无 | [D03.patch](patches/D03.patch) | [combined19](series/combined19.series) |
| [U24](prs/U24-pr.md) | 无 | [U24.patch](patches/U24.patch) | [combined19](series/combined19.series) |
| [M139](prs/M139-pr.md) | 无 | [M139.patch](patches/M139.patch) | [combined19](series/combined19.series) |
| [U05](prs/U05-pr.md) | 无 | [U05.patch](patches/U05.patch) | [combined19](series/combined19.series) |
| [F17](prs/F17-pr.md) | 无 | [F17.patch](patches/F17.patch) | [combined19](series/combined19.series) |
| [U12](prs/U12-pr.md) | 无 | [U12.patch](patches/U12.patch) | [combined19](series/combined19.series) |
| [U13](prs/U13-pr.md) | 无 | [U13.patch](patches/U13.patch) | [combined19](series/combined19.series) |
| [U14](prs/U14-pr.md) | [U13.patch](patches/U13.patch) | [U14.patch](patches/U14.patch) | [combined19](series/combined19.series) |
| [U27a](prs/U27a-pr.md) | 无 | [U27a.patch](patches/U27a.patch) | [combined19](series/combined19.series) |
| [M09](prs/M09-pr.md) | 无 | [M09.patch](patches/M09.patch) | [combined19](series/combined19.series) |
| [U26e](prs/U26e-pr.md) | 无 | [U26e.patch](patches/U26e.patch) | [combined19](series/combined19.series) |
| [U26b](prs/U26b-pr.md) | 无 | [U26b.patch](patches/U26b.patch) | [combined19](series/combined19.series) |
| [U26c](prs/U26c-pr.md) | 无 | [U26c.patch](patches/U26c.patch) | [combined19](series/combined19.series) |
| [U09](prs/U09-pr.md) | 无 | [U09.patch](patches/U09.patch) | `U09` |
| [U16](prs/U16-pr.md) | 无 | [U16.patch](patches/U16.patch) | `U16` |
| [M168](prs/M168-pr.md) | 无 | [M168.patch](patches/M168.patch) | `M168` |
| [M202、M203](prs/M202-pr.md) | 无 | [M202.patch](patches/M202.patch) | `M202` |
| [M198](prs/M198-pr.md) | 无 | [M198.patch](patches/M198.patch) | [row-values](series/row-values.series) |
| [U33、U34、U35、U36](prs/U33-pr.md) | 无 | [U33.patch](patches/U33.patch) | `U33` |
| [M68](prs/M68-pr.md) | 无 | [M68.patch](patches/M68.patch) | `M68` |
| [M31、M141、M169、M103、M119、M140、M32、M135](prs/loops-pr.md) | 无 | [loops.patch](patches/loops.patch) | `loops` |
| [M174、M192、M193](prs/M174-pr.md) | 无 | [M174.patch](patches/M174.patch) | `M174` |
| [M194](prs/M194-pr.md) | 无 | [M194.patch](patches/M194.patch) | [math-raw](series/math-raw.series) |
| [M189](prs/M189-pr.md) | 无 | [M189.patch](patches/M189.patch) | `reference-P72` |
| [M188](prs/M188-pr.md) | 无 | [M188.patch](patches/M188.patch) | [typed](series/typed.series) |
| [U39、U44、M171](prs/words-pr.md) | [F24.patch](patches/F24.patch) → [rounding-after-1643.patch](patches/rounding-after-1643.patch) → [U38-after-rounding.patch](patches/U38-after-rounding.patch) | [words-after-U38.patch](patches/words-after-U38.patch) | [typed-keys](series/typed-keys.series) |
| [U38](prs/U38-pr.md) | [F24.patch](patches/F24.patch) → [rounding-after-1643.patch](patches/rounding-after-1643.patch) | [U38-after-rounding.patch](patches/U38-after-rounding.patch) | [typed-keys](series/typed-keys.series) |
| [U40、U42、M172、M180、M173](prs/rounding-pr.md) | [F24.patch](patches/F24.patch) | [rounding-after-1643.patch](patches/rounding-after-1643.patch) | [typed-keys](series/typed-keys.series) |

## 已有 PR

| 主题 | 先应用 | 本 PR 补丁 | 复测组合 |
|---|---|---|---|
| [F21](updates/F21-pr.md) | 无 | [F21.patch](patches/F21.patch) | [combined19](series/combined19.series) |
| [F22](updates/F22-pr.md) | 无 | [F22.patch](patches/F22.patch) | [combined19](series/combined19.series) |
| [F24](updates/F24-pr.md) | 无 | [F24.patch](patches/F24.patch) | [combined19](series/combined19.series) |
| [N01](updates/N01-pr.md) | 无 | [N01.patch](patches/N01.patch) | [combined19](series/combined19.series) |
| [U07](updates/U07-pr.md) | 无 | [U07.patch](patches/U07.patch) | [combined19](series/combined19.series) |

## 暂缓 PR

| 主题 | 先应用 | 本 PR 补丁 | 复测组合 |
|---|---|---|---|
| [M128、M129、M156](review/M128-pr.md) | 无 | [M128.patch](patches/M128.patch) | `M128` |
| [M197](review/M197-pr.md) | 无 | [M197.patch](patches/M197.patch) | `M197` |

## 厂商提案

[F28](vendor/F28-pr.md) 使用 [LayerNorm 原型](repro/P800-LayerNorm.zip)，没有改动 XDNN 源码。
