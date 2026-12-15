# FlagTree 提交包 · 官方独立验证版

2026-12-15　[离线审阅页](index.html) · [逐 PR 结论](pr-patches.md) · [13 项补证](remaining.md) · [343 个编号](screening.csv) · [变更](changes.md)

**8 份 FlagTree PR 满足本轮门槛**，其中 7 份新稿、1 份更新。36 份暂缓。没有新增 P800 运行。5 份采用完全匹配的本地实卡记录，3 份只涉及编译或主机。没有查询远端。

~~~mermaid
flowchart LR
 A[44 份 FlagTree 候选] --> B[44 份独立构建]
 B --> C[5 份复用同条件实卡回执]
 B --> D[3 份仅需编译或构建]
 B --> E[36 份待复核]
 C --> F[8 份可提交或更新]
 D --> F
~~~

| 目录 | 稿件 | 使用范围 |
|---|---|---|
| issues | 59 份新 Issue | 包括 U26h，PR 暂缓时只陈述已证实的问题 |
| prs | 7 份新 PR | D05、M124、M128、M168、M189、M197、U16 |
| updates | 7 份 Issue 与 1 份 PR | 沿用已有编号，PR 为 F22 / #1641 |
| review | 1 份 Issue 与 36 份 PR | M159 及未达到独立验证条件的 PR |
| vendor | 2 份 | XDNN F28 Issue 和原型建议，无厂商实现补丁 |

合计 113 份稿件。原 342 个编号保留，另加 U26h。M198 的 Issue 保留，独立补丁与 row-values 的结果分别记录。[MiniLM](MiniLM.md) · [D05 和 M175](D05-M175.md) · [跨行重叠](overlap.md) · [LayerNorm](LayerNorm.md)

## 验收规则

官方基线 c4133920ea8851ec60f756f3c8b2a75425b7c778，Git 树 4cecdb3fa8956abdc5c6cda50491fd072f4429b7。逐份使用只读官方 Git 对象、独立索引、对象目录与源码副本。按 [补丁表](pr-patches.csv) 只应用本 PR 与声明前置。XPU Release 使用 CPython 3.10、LLVM 22、XTDK 19。复用通过源文件、编译选项与传递依赖校验的对象缓存，变更对象单独编译，各树重新链接、生成位码并实测库加载。M189 单独冷构建分析目标。其余构建使用受检缓存。

本机没有可用的 P800 节点或 xpu-smi，原租约入口连接外部设备。按本地限制未启动远程作业。回收的 P800 记录逐项匹配基线、补丁 SHA、应用树与运行树、库、位码、固定模块、输入、KL3 目标及运行前后自检。主机 3 的 6 号卡按 eligible、reserved 和作业时间对应租约，原日志未单列租约 ID。套件总数包含编译项。M174 和 loops 只有部分测试满足条件，M194 有同树失败。sdnn 有本地编译检查失败。U33 的历史发射回执有 98 项通过，现有驱动无法重建原请求的执行正文，暂不验收。其余缺口详见 [逐份清单](evidence/pr-verification.csv)。

## 查证

- [补丁顺序与冲突](compatibility.md) 涵盖 80 片、109 条路径与 1,892 个方向。兼容不等于设备验收。
- [分项记录](results.csv) 保留 262 条历史记录，另列 131 条新检查或复用项，不跨行相加。新表中路径相对本包，旧路径沿用项目根。原始日志哈希按解压后字节计算。
- [证据读法](evidence/README.md) · [本轮分项](evidence/new-results.csv) · [稿件对应与哈希](draft-audit.csv) · [当前元数据](submission.json) · [包内校验](SHA256SUMS)
- 保留原 final 目录与历史清单。本包供本地审阅，包含本地路径和归档输入。对外只选对应稿件、补丁及公开 repro 附件。

## 解压后核验

在项目根目录将 BUNDLE 指向解压出的提交包根，先核对文件、逐项证据和通过门槛，再从本地仓库的临时索引验证所有补丁顺序。

~~~bash
python3 -B "$BUNDLE/check_evidence.py"
python3 -B "$BUNDLE/check_series.py" --repo ../FlagTree-official
~~~

[构建与取证代码快照](evidence/build-and-check-sources.zip) · [独立验证摘要](evidence/verification.json) · [索引增补检查](evidence/index-sync.json) · [顺序检查原输出](evidence/series-check.txt)
