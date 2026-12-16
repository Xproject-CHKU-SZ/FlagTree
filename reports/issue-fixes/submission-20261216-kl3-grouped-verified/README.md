# FlagTree · P800 KL3 全量复验 · 2026-12-16

[浏览 Issue 和 PR](index.html) · [逐稿清单](review.csv) · [逐 PR 验收](evidence/pr-verification.csv) · [独立与组合结果](evidence/final-scope.csv) · [失败原因与复验](evidence/diagnosis.md) · [复现命令](reproduction.md)

本地版本，未向 GitHub 发布。官方基线 `19c3e5ba5d7106a00908ce338f5cca2b5c3c949d`，基线树 `5e017e6cd44f13269312171250e876c598e3339e`。XPU Release、LLVM 22、XTDK 19、Python 3.10，设备为 P800 KL3、PyTorch 2.9.0+cu129。采用按输入匹配的编译对象缓存，M189 的分析目标另做冷编译。

## 验收结果

110 组原计划均有结果。109 组正常结束，另 1 组为 [M174 安全停机](evidence/M174.md)。保留故障后另做 1 组修复版复验和 6 组隔离对照。早期记录已有 2 组，后续队列完成 75 组，恢复后补测 32 组并完成 M174 复验。

共核对 116 份完成运行的设备回执，66 组全过，50 组含失败。另有 121 份主机、离线及构建核验。不同树上的交叉回归仅作比较，不能累加为独立用例。

|41 份 PR 的验收结论|数量|对应范围|
|---|---:|---|
|独立修复在附件范围内通过|30|仅限实测范围|
|组合通过，单独未全过|5|M194、M198、sdnn、F24、words|
|对象复制和 ABI 通过|1|M188，整数搬运另测|
|仅主机验证|3|F22、M168、M189|
|保真上传通过，直传仍受限|1|M202|
|补充回归测试|1|U09，两版均通过|

M158 只有问题稿，已核对 5 份历史记录。缺少原始模型输入，本轮没有整模结论。

```mermaid
flowchart LR
 A["原计划 110 组"] --> B["正常结束 109 组"]
 A --> C["M174 停机 1 组"]
 C --> D["修复版复验 8/8"]
 B --> E["核对 116 份完结回执"]
 D --> E
 F["补充对照 6 组"] --> E
 E --> G["独立修复和组合回归分列"]
```

## 直接依赖的整合

原 66 份 Issue、44 份 PR 整理为 56 份 Issue、41 份 PR。另保留 2 份补充稿。以下三组均比对过整合前后的源码树。既有官方编号原样保留，其余使用本地编号。

|原 Issue|原 PR|本地整合稿|依赖原因|
|---|---|---|---|
|U13、U14|U13 + U14|[Issue U13](issues/U13-issue.md) / [PR U13](prs/U13-pr.md)|在 `LoadStoreOpToLLVM.cpp` 中转换描述符基址、范围、行距与偏移。在 `TritonToTritonXPUPass.cpp` 中让满足对齐要求的连续二维 BF16 块通过描述符搬运。暂存会生成 `MakeTensorDescOp`，只有前一步能把它转换为设备可执行的复制操作。|
|U33、U34、U35、U36、U37|U33 + U37|[Issue U33](issues/U33-issue.md) / [PR U33](prs/U33-pr.md)|只复用调用入口，每次发射重新读取流、设备缓存及回调，缺失选项按关闭处理。缓存键区分网格、类型和浮点位型，构造标量时保留负零。两处都要保留符号，否则命中旧内核时不会再构造标量。|
|F24、M172、M173、M180、U40、U42|F24 + rounding|[Issue #1642](updates/F24-issue.md) / [PR #1643](updates/F24-pr.md)|按保留位的奇偶性就近取偶，保留 NaN 和共享加载的舍入位置。用 APFloat 转换常量并保留搬运位型。掩码统计、谓词和填充都经过新增的 `SDNNRounding.cpp`，在这一入口限制谓词反转并分步计算均值、中心平方和与计数。|

## 复核入口

- [作业对照](evidence/queue.csv)保留原作业与恢复后的关联。[实卡检查](evidence/device-checks.csv)记录空闲检查、协调器租约、预检、运行前后自检和释放凭据。每份正常完结回执的三次自检均为 2080。
- [失败明细](evidence/failures.csv)逐项列出失败现象、具体原因、修正、复验树和回执。[分项结果](evidence/device-cases.csv)、[运行汇总](results.csv)与[计时](evidence/timing.csv)分列。M202 直传限制仍在，保真上传另有 4/4 回执。
- [补丁](pr-patches.csv)和[源码树](evidence/plan.json)给出独立与组合的次序。[构建记录](evidence/builds.json)含 60 棵树。8 份等价性记录包含 7 种不同的补丁顺序，每种均重算 Git 树，静态应用检查没有单独作为通过证据。
- [附件](evidence/attachments.csv)含 50 个原始复现包的对照，另有 3 个整合入口包。99 份去重后的原 Python 文件逐字节保留，新增 1 份 M202 保真上传测试。[输入清单](evidence/test-inputs.csv)只说明脚本被哪些作业使用。原说明中的旧结果仅为历史资料。
- [回归与修复范围](fix-vs-tests.md)及[空核逐项对照](evidence/empty.md)。未把组合回归要求写进独立修复的依赖。
- 原始回执位于项目的 `work/2026-12-16/issue-pr-summary/concise/grouped`。压缩日志按原逻辑路径回读，校验原始字节。包内校验文件为 `SHA256SUMS`。
