# 逐份 PR 的基线、依赖与验证

从 `c4133920ea8851ec60f756f3c8b2a75425b7c778` 开始，每行单独选用。完整补丁指纹、实测树和附件见 [CSV](pr-patches.csv)。应用树与实测树不同的行，以正文的实测边界为准。

| 稿件 | 状态 | 前置顺序 | 提交补丁 | 主要回执对应顺序 |
|---|---|---|---|---|
| [M175](prs/M175-pr.md) | 新 PR | 无 | [M175.patch → M175-test.patch](series/M175-with-test.series) | [M175-alone](series/M175.series) |
| [D05](prs/D05-pr.md) | 新 PR | 无 | [D05-full.patch](series/D05-single-bundle.series) | [D05Region](series/D05-single-bundle.series) |
| [M124](prs/M124-pr.md) | 新 PR | 无 | [M124.patch](series/M124.series) | [R124](series/M124.series) |
| [U06、U29c、M176、M179、M190](prs/sdnn-pr.md) | 新 PR | 无 | [U06-U29c.patch](series/U06-U29c.series) | [Rows24](series/rows-after-1643.series) |
| [U08a](prs/U08a-pr.md) | 新 PR | 无 | [U08a.patch](series/U08a.series) | [Anchor08](series/U08a.series) |
| [U19](prs/U19-pr.md) | 新 PR | 无 | [U19.patch](series/U19.series) | [Dense19](series/U19.series) |
| [U20](prs/U20-pr.md) | 新 PR | 无 | [U20.patch](series/U20.series) | [fixed](series/combined19.series) |
| [U37](prs/U37-pr.md) | 新 PR | U33.patch | [U37.patch](series/sign.series) | [KeySign](series/sign.series) |
| [D03](prs/D03-pr.md) | 新 PR | 无 | [D03.patch](series/D03.series) | [fixed](series/combined19.series) |
| [U24](prs/U24-pr.md) | 新 PR | 无 | [U24.patch](series/U24.series) | [fixed](series/combined19.series) |
| [M139](prs/M139-pr.md) | 新 PR | 无 | [M139.patch](series/M139.series) | [fixed](series/combined19.series) |
| [U05](prs/U05-pr.md) | 新 PR | 无 | [U05.patch](series/U05.series) | [fixed](series/combined19.series) |
| [F17](prs/F17-pr.md) | 新 PR | 无 | [F17.patch](series/F17.series) | [fixed](series/combined19.series) |
| [U12](prs/U12-pr.md) | 新 PR | 无 | [U12.patch](series/U12.series) | [fixed](series/combined19.series) |
| [U13](prs/U13-pr.md) | 新 PR | 无 | [U13.patch](series/U13.series) | [fixed](series/combined19.series) |
| [U14](prs/U14-pr.md) | 新 PR | U13.patch | [U14.patch](series/U14.series) | [fixed](series/combined19.series) |
| [U27a](prs/U27a-pr.md) | 新 PR | 无 | [U27a.patch](series/U27a.series) | [fixed](series/combined19.series) |
| [M09](prs/M09-pr.md) | 新 PR | 无 | [M09.patch](series/M09.series) | [fixed](series/combined19.series) |
| [U26e](prs/U26e-pr.md) | 新 PR | 无 | [U26e.patch](series/U26e.series) | [fixed](series/combined19.series) |
| [U26b](prs/U26b-pr.md) | 新 PR | 无 | [U26b.patch](series/U26b.series) | [fixed](series/combined19.series) |
| [U26c](prs/U26c-pr.md) | 新 PR | 无 | [U26c.patch](series/U26c.series) | [fixed](series/combined19.series) |
| [U09](prs/U09-pr.md) | 新 PR | 无 | [U09.patch](series/U09.series) | [U09](series/U09.series) |
| [U16](prs/U16-pr.md) | 新 PR | 无 | [U16.patch](series/U16.series) | [U16](series/U16.series) |
| [M168](prs/M168-pr.md) | 新 PR | 无 | [M168.patch](series/M168.series) | [Retry168](series/M168.series) |
| [M202、M203](prs/M202-pr.md) | 新 PR | 无 | [M202.patch](series/M202.series) | [Int202](series/M202.series) |
| [M198](review/M198-pr.md) | 待复核 | 无 | [M198.patch](series/M198.series) | [CombinedRows](series/legacy-row-values.series) |
| [U33、U34、U35、U36](prs/U33-pr.md) | 新 PR | 无 | [U33.patch](series/U33.series) | [Jit33](series/U33.series) |
| [M68](prs/M68-pr.md) | 新 PR | 无 | [M68.patch](series/M68.series) | [Core68](series/M68.series) |
| [M31、M141、M169、M103、M119、M140、M32、M135](prs/loops-pr.md) | 新 PR | 无 | [loops.patch](series/loops.series) | [LoopFix](series/loops.series) |
| [M174、M192、M193](prs/M174-pr.md) | 新 PR | 无 | [M174.patch](series/M174.series) | [Math16](series/M174.series) |
| [M194](prs/M194-pr.md) | 新 PR | 无 | [M194.patch](series/M194.series) | [MathRaw](series/math-raw.series) |
| [M189](prs/M189-pr.md) | 新 PR | 无 | [M189.patch](series/M189.series) | [PublishP72](series/reference-P72.series) |
| [M188](prs/M188-pr.md) | 新 PR | 无 | [M188.patch](series/M188.series) | [PublishP72](series/reference-P72.series) |
| [U39、U44、M171](prs/words-pr.md) | 新 PR | F24.patch → rounding-after-1643.patch → U38-after-rounding.patch | [words-after-U38.patch](series/words.series) | [Typed](series/typed.series) |
| [U38](prs/U38-pr.md) | 新 PR | F24.patch → rounding-after-1643.patch | [U38-after-rounding.patch](series/descriptors.series) | [Typed](series/typed.series) |
| [U40、U42、M172、M180、M173](prs/rounding-pr.md) | 新 PR | F24.patch | [rounding-after-1643.patch](series/rounding.series) | [TypedKeys](series/typed-keys.series) |
| [F21](updates/F21-pr.md) | 更新原 PR | 无 | [F21.patch](series/F21.series) | [fixed](series/combined19.series) |
| [F22](updates/F22-pr.md) | 更新原 PR | 无 | [F22.patch](series/F22.series) | [fixed](series/combined19.series) |
| [F24](updates/F24-pr.md) | 更新原 PR | 无 | [F24.patch](series/F24.series) | [fixed](series/combined19.series) |
| [N01](updates/N01-pr.md) | 更新原 PR | 无 | [N01.patch](series/N01.series) | [fixed](series/combined19.series) |
| [U07](updates/U07-pr.md) | 更新原 PR | 无 | [U07.patch](series/U07.series) | [fixed](series/combined19.series) |
| [M128、M129、M156](prs/M128-pr.md) | 新 PR | 无 | [M128.patch](series/M128.series) | [R128](series/M128.series) |
| [M197](prs/M197-pr.md) | 新 PR | 无 | [M197.patch](series/M197.series) | [CorrectRows](series/M197.series) |

另列 [F28 厂商原型](vendor/F28-pr.md)，仅有 [复现及原型附件](repro/P800-LayerNorm.zip)。
