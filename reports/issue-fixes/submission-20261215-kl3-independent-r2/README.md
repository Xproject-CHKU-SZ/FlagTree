# FlagTree 官方独立验证 · R2

2026-12-15　[离线审阅页](index.html) · [逐份判定](pr-patches.md) · [验证清单](evidence/pr-verification.csv) · [343 个编号](screening.csv) · [分项结果](results.csv) · [设备自检](evidence/closeout/device-runs.csv)

从 20:53 独立版的 36 份待复核 PR 中补齐 **27 份**。现有 44 份 FlagTree PR 中 35 份通过、9 份暂缓。M159 是单独的待复核 Issue。未查询 GitHub，未对外提交。

~~~mermaid
flowchart LR
 A[44 份 FlagTree PR] --> B[原通过 8]
 A --> C[原待复核 36]
 C --> D[新增通过 27]
 C --> E[自身失败或缺记录 8]
 C --> F[前置未通过 1]
 B --> G[通过 35]
 D --> G
 E --> H[待复核 9]
 F --> H
~~~

| 分类 | 稿件数 | 说明 |
|---|---:|---|
| issues | 59 | 新 Issue，含 M198 及 U26h |
| prs | 30 | 新 PR，D03 和 U33 有重叠，落地时择一 |
| updates | 12 | 7 份 Issue 更新和 5 份 PR 更新 |
| review | 10 | 9 份 PR 和 M159 Issue |
| vendor | 2 | XDNN F28 问题与原型，单列 |

113 份稿件中有 68 份 Issue、45 份 PR 或提案。35 份通过的 FlagTree PR 中，3 份仅需主机或编译，32 份包含 P800 记录。M202 用实卡存储核对解释器写回，算术在主机进行。各套件中可以含编译用例。

## 三项关键结论

- [M198](M198.md) 单补丁实卡读写 0/12。M128 → M198 和最终四补丁均为 12/12，分别保留对照。前置的通过不计入 M198 单补丁。
- [U33](evidence/closeout/u33/Jit33-launch/match.json) 主机 44/44、发射套件 98/98。新请求与实际命令、正文、两份输入和加载库相符。旧正文不符回执只作历史记录。
- [M159](MiniLM.md) 4 组原始长输入均为 64×64 分块，实际发射双求和融合核。历史失败的是 16×32，原库缺失。没有整模任务得分结论。

## 验收范围

官方基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`，基线树 `4cecdb3fa8956abdc5c6cda50491fd072f4429b7`。沿用 20:53 版逐 PR 的独立应用树、源码和构建。XPU Release、CPython 3.10、LLVM 22、XTDK 19。核对补丁顺序、变更、构建与实际加载的库、位码、测试输入和对应实卡条件。单独记录 [80 片补丁与 110 种顺序](compatibility.md) 和 1,892 个方向的应用检查。

测试机 3 的 6 号卡使用项目 coordinator 预留及复查。原生矩阵乘、加一、回读和同步核对 2080。缺完整自检的 M188 初次中断不计通过。U38 自身 40/40，前置 rounding 尚未通过，暂缓提交。计时和数值分列，旧组合数据仅作对照。

[修订清单](changes.md) · [稿件哈希](draft-audit.csv) · [补丁及顺序](pr-patches.csv) · [13 项补证](remaining.md) · [证据说明](evidence/README.md) · [统计](evidence/verification.json) · [索引增补](evidence/index-sync.json)

## 解压核验

在项目根将 BUNDLE 指向解压后的包目录。验证程序只读本地证据，补丁在临时索引中验证。

~~~bash
python3 -B "$BUNDLE/check_evidence.py"
python3 -B "$BUNDLE/check_series.py" --repo ../FlagTree-official
~~~

[包内校验清单](SHA256SUMS) · [补丁核验输出](evidence/series-check.txt) · [界面核验](evidence/ui-check.txt)。本包包含本地路径和运行取证，供本地审阅。原独立版、final 版及其原始校验清单保留。
