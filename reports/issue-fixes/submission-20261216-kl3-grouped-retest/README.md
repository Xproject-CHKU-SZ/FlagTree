# FlagTree · P800 KL3 依赖整合与新版复测

[浏览 Issue 和 PR](index.html) · [逐稿清单](review.csv) · [逐项结果](results.csv) · [补丁和序列](pr-patches.csv) · [本轮验收](evidence/pr-verification.csv) · [空核对照](evidence/empty.md)

官方 `main` 为 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`，基线树 `5e017e6cd44f13269312171250e876c598e3339e`。本地官方副本与远端一致。在独立目录构建 XPU Release，使用 LLVM 22、XTDK 19、Python 3.10，P800 环境为 PyTorch 2.9.0+cu129。构建复用匹配输入的对象缓存，M189 的分析目标冷编译。未将旧回执计入本轮。

共 56 份 Issue、2 份补充稿和 41 份 PR。每个存在直接依赖的修复组合只保留一份 Issue 和一份 PR。已有线上记录保留对应编号。本地文件未发布。

```mermaid
flowchart LR
  A["66 份 Issue"] --> C["整合 3 组直接依赖"]
  B["44 份 PR"] --> C
  C --> D["56 份 Issue + 41 份 PR"]
  D --> E["新版基线、单独修复、组合对照"]
  E --> F["空核、仿射和额外回归分列"]
```

## 分组

|原 Issue 稿|原 PR 稿|现 Issue 与 PR|整合依据|
|---|---|---|---|
|U13、U14|U13 + U14|[Issue U13](issues/U13-issue.md) / [PR U13](prs/U13-pr.md)|在 `LoadStoreOpToLLVM.cpp` 中转换描述符基址、范围、行距与偏移。在 `TritonToTritonXPUPass.cpp` 中让满足对齐要求的连续二维 BF16 块通过描述符搬运。暂存会生成 `MakeTensorDescOp`，只有前一步能把它转换为设备可执行的复制操作。|
|U33、U34、U35、U36、U37|U33 + U37|[Issue U33](issues/U33-issue.md) / [PR U33](prs/U33-pr.md)|只复用调用入口，每次发射重新读取流、设备缓存及回调，缺失选项按关闭处理。缓存键区分网格、类型和浮点位型，构造标量时保留负零。两处都要保留符号，否则命中旧内核时不会再构造标量。|
|F24、M172、M173、M180、U40、U42|F24 + rounding|[Issue #1642](updates/F24-issue.md) / [PR #1643](updates/F24-pr.md)|按保留位的奇偶性就近取偶，保留 NaN 和共享加载的舍入位置。用 APFloat 转换常量并保留搬运位型。掩码统计、谓词和填充都经过新增的 `SDNNRounding.cpp`，在这一入口限制谓词反转并分步计算均值、中心平方和与计数。|

各组整合补丁已分别与原补丁按序应用的 Git 树比对，一一相同。#1642 / #1643 的整合稿是本地更新稿，线上内容未改。M158 只有问题稿和历史结果，未附原始输入，不具备新版整模复测条件。

## 本轮进度

构建并校验 56 棵源码树，主机与附加核验已留存 116 份记录。实卡 77/110 组有完整回执，55 组全部通过，22 组含失败或不完整结果，33 组待测。基线、前置和单独修复的失败都保留。不同树下的同一套件只用于对照，不累计成用例总数。

PR 状态为主机通过 3 份、待复核 6 份、待实卡 20 份、范围通过 12 份。主机通过仅限无设备项目。单独修复和组合中存在失败或缺项时不能据此判为全覆盖。

**实卡队列已停止。** 最后一项为 `base / M174`，现场保存在原工作目录。

**设备复测尚未完成。** [剩余任务](evidence/pending.csv)按源码树和作业区分，未使用旧版实卡成绩补齐。

## 查看证据

- [构建与位码](evidence/builds.json)、[源码树及补丁哈希](evidence/plan.json)、[附件核对](evidence/attachments.csv)。`static` 仅记录源码兼容性。
- [复现命令](reproduction.md)和 [PR 结果](evidence/pr-verification.csv)。`series/` 中各文件按行给出仓库根目录下应用的补丁路径，均相对于提交包。
- 50 个来源附件的测试文件逐字节保留。[输入清单](evidence/test-inputs.csv)区分已装入与待执行，不根据文件存在判定通过。另有 3 个按组整合的入口包，按子目录隔离同名脚本。历史说明不作为本轮成绩。
- [回归与修复范围](fix-vs-tests.md)。空核和仿射、FP64 直传和按字节上传、主机 ABI 和实卡整数搬运均分开记录。
- 本地原始回执相对路径以 `work/2026-12-16/issue-pr-summary/concise/grouped` 为根。日志按原文件名读取，压缩日志用解压后的字节核验。
