# FlagTree · P800 KL3 修复依赖复核 · 2026-12-16

[浏览 Issue 和 PR](index.html) · [五份原稿的依赖判定](fix-vs-tests.md) · [旧编号对照](evidence/aliases.csv) · [逐 PR 验收](audit.md) · [补丁清单](pr-patches.csv) · [复现命令](reproduction.md)

**本地稿，未提交 GitHub。** 上一版按补丁能否应用、某一编译阶段能否通过来划分依赖，遗漏了实际调用、搬运和常量构造的条件。本版对照 Issue 的复现输入，检查缺少哪一项改动会让原问题继续出现。5 份待核 PR 连同另 3 份关联 PR 从 8 份归为 3 份。对应的 16 份 Issue 稿归为 3 份。

|原稿及相关修复|本版 Issue / PR|实际构建的 Git 树|本轮 P800 结果|
|---|---|---|---|
|M174、M194|[M174](issues/M174-issue.md) / [M174](prs/M174-pr.md)|`5eb2a0d915fe`|直接调用 3/3，常规数学路径 8/8|
|M128、M198|[M128](issues/M128-issue.md) / [M128](prs/M128-pr.md)|`ff1b6b8b3400`|同址加载 12/12，搬运 233/233|
|F24、sdnn、U33、words|[#1642](updates/F24-issue.md) / [#1643](updates/F24-pr.md) 本地更新稿|`ddc0f650f292`|统计与填充 78/78，取负等 60/60，去重 126/126。仿射 27/27，非 SDNN 空核 3/18，另加 M175 为 18/18|

```mermaid
flowchart LR
    A["目标选库 M194"] --> B["向量 tanh M193"] --> C["M174 一份 Issue 和 PR"]
    D["掩码搬运 M128"] --> E["同址加载 M198"] --> F["M128 一份 Issue 和 PR"]
    G["行布局与同步 sdnn"] --> H["掩码统计 F24"]
    I["F24 共享加载转换"] --> J["BF16 行契约"]
    K["缓存键 U36 和标量 U37"] --> L["带符号填充"]
    M["标量 U37"] --> N["取负 U39"]
    H --> O["#1642 和 #1643 本地更新稿"]
    J --> O
    L --> O
    N --> O
    P["M175 空核"] -. "仅回归对照" .-> O
```

## 稿件与范围

43 份 Issue（36 份新建稿、7 份更新稿），36 份 PR（31 份新建稿、5 份更新稿），另有 2 份补充稿。只有带 `#` 的既有编号属于官方记录。#1642 / #1643 此处仅指本地扩展内容，线上版本没有改动。原来已经整合的 U13 与 U14 保持一组。

本轮对 3 个整合补丁分别从官方基线独立构建，验证了 7 棵树。其余 33 份 PR 复用同基线回执，未重复上机。27 份自身范围通过，3 份仅主机通过，M188 的对象和 ABI 单独通过，M202 仍有 FP64 直传限制，U09 为补充测试。M158 只有问题稿，原始整模输入缺失，未给出整模结论。

## 环境和回执

官方基线 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`，基线树 `5e017e6cd44f13269312171250e876c598e3339e`。XPU Release、LLVM 22、XTDK 19、Python 3.10、PyTorch 2.9.0+cu129、P800 KL3。测试使用隔离构建，核对了实际加载的编译库、输入脚本和补丁哈希。

- 新增 [22 份实卡回执](evidence/device-checks.csv)，19 组全部通过。另 3 组为去掉负零构造、去掉缓存修复的对照以及含非 SDNN 空核的混合回归。22 次预检、运行前后自检均为 2080，协调器租约均已释放。未重放[历史 716 故障](evidence/M174.md)。
- 新增 12 份主机套件和 4 份离线探针。其中仅改数学实现的直接链接对照为 0/3，其余 15 份全过。[逐项归因](evidence/diagnosis.md)列出失败和对应复验。[空核对照](evidence/empty.md)单列 18 项。包含 15 项基线失败的套件仍记 30/45。
- [运行汇总](results.csv)保留前版 237 份回执和新增 38 份回执。旧树、对照树、同一用例的交叉执行不累加为本轮独立通过数。[原计划](evidence/queue.csv)和[前版元数据](evidence/previous/receipt-map.json)只用于追溯。
- [本版构建](evidence/builds.json)与[交付顺序](evidence/plan.json)对应 36 份 PR。3 个整合补丁可各自直接应用，分步与另一顺序逐一比对 Git 树。[对照顺序](evidence/comparison-plan.json)保留了实际构建名，压缩包内补丁使用可读文件名，内容及 SHA-256 不变。
- [复现附件](evidence/attachments.csv)共 39 个。先前 100 份按内容去重的 Python 文件均保留，另附本轮使用的离线探针。各自 SHA-256 见[输入清单](evidence/test-inputs.csv)。[逐稿清单](review.csv)、[对应关系](issue-links.csv)、[验收明细](evidence/pr-verification.csv)及[判定边界](evidence/final-scope.csv)均对应本版。
- 原始回执位于项目 `work/2026-12-16/issue-pr-summary/concise/grouped/`，按 [results.csv](results.csv) 中路径定位。日志按逻辑原名解压核对。压缩包内文件清单为 `SHA256SUMS`。
