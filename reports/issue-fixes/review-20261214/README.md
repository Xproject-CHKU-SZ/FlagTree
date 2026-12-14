# FlagTree 已提交 PR 与本地修复核对

> **[最新修订与跨精度核对](precision/index.html)　·　[复测报告](precision/README.md)**　以下为修订前的 GitHub 与首轮复测快照。旧草稿仍待审核，未对外更新。

2026-12-14 13:56 北京时间　·　[flagos-ai/FlagTree](https://github.com/flagos-ai/FlagTree)　·　f-zhaoweiming　·　[main c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875)

**5 个 PR 的 XPU 构建都因等待维护者批准超过 30 天而到期，编译和测试均未开始。** 5 对 Issue 和 PR 全部开放，未合并。CLA 和自动标签成功。#1465、#1643 另有合并冲突。

**12 月 14 日 P800 新复测**　5 份移植补丁的专项用例逐项通过，叠加后 Python 测试 143/143。当前工作区用指定依赖重编后 141/143，SiLU 有实质错值，另有一项取模读取的拒绝预期不符。 [查看四组对照与反例](retest/%E5%A4%8D%E6%B5%8B.html) · [实测回执](retest/%E5%9B%9E%E6%89%A7.zip)

![5 个 PR 的 CI、合并和本地检查结果](CI.svg)

[5 份更新草稿](%E6%9B%B4%E6%96%B0%E8%8D%89%E7%A8%BF.md) · [议题清单](%E8%AE%AE%E9%A2%98%E6%B8%85%E5%8D%95.csv) · [逐次工作流](Actions.csv) · [本地历史审核](../review-20261212/%E5%AE%A1%E6%A0%B8.html) · [问题索引](../../FlagTree%E9%97%AE%E9%A2%98%E4%BF%AE%E5%A4%8D%E7%B4%A2%E5%BC%95.html)

## 先处理哪一项

建议先审 **#1641** 的编译修正。**#1465、#1643** 需核对移植时的冲突处理。**#1646** 需用匹配的 XTDK 检查 LLVM 插件。**#1652** 需区分取负路径。5 个 PR 都沿用原编号。

| 原 PR | 本地编号与主题 | Issue | 最新提交 | 主干合并 | 格式差异 | XPU 构建 | 审核材料 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) | F22　广播常量折叠断言 | [#1640](https://github.com/flagos-ai/FlagTree/issues/1640) | [dbfd4b7fa](https://github.com/flagos-ai/FlagTree/pull/1641/commits/dbfd4b7fafae7b2229c246f46e8d7d3488e0b989) | 无文本冲突 | 无 | [审批到期](https://github.com/flagos-ai/FlagTree/actions/runs/43382452810) | [候选补丁](patches/PR-1641-F22.patch) |
| [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) | U07　SDNN SiLU 查表 | [#1651](https://github.com/flagos-ai/FlagTree/issues/1651) | [bd2f5ee9a](https://github.com/flagos-ai/FlagTree/pull/1652/commits/bd2f5ee9ae30ea5430b880415b17e7684b73e46d) | 无文本冲突 | 1 个文件 | [审批到期](https://github.com/flagos-ai/FlagTree/actions/runs/43536170787) | [候选补丁](patches/PR-1652-U07.patch) |
| [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) | N01　分组向量指数 | [#1645](https://github.com/flagos-ai/FlagTree/issues/1645) | [d6e32a1c8](https://github.com/flagos-ai/FlagTree/pull/1646/commits/d6e32a1c81b05e70ff1cb6b064302f0c51c7e53b) | 无文本冲突 | 3 个文件 | [审批到期](https://github.com/flagos-ai/FlagTree/actions/runs/43382451802) | [候选补丁](patches/PR-1646-N01.patch) |
| [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) | F21　SDNN 一维取模读取 | [#1458](https://github.com/flagos-ai/FlagTree/issues/1458) | [3e8945377](https://github.com/flagos-ai/FlagTree/pull/1465/commits/3e8945377efc4504c687b82cb7fc49f1a13ee03b) | 1 处冲突 | 无 | [审批到期](https://github.com/flagos-ai/FlagTree/actions/runs/42364970130) | [候选补丁](patches/PR-1465-F21.patch) |
| [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) | F24　KL3 BF16 舍入与 NaN | [#1642](https://github.com/flagos-ai/FlagTree/issues/1642) | [0d37ddbb4](https://github.com/flagos-ai/FlagTree/pull/1643/commits/0d37ddbb42bb806b0302e3152feab8fce8cdd151) | 2 处冲突 | 3 个文件 | [审批到期](https://github.com/flagos-ai/FlagTree/actions/runs/43382453908) | [候选补丁](patches/PR-1643-F24.patch) |

5 份候选分别基于干净的 c85deb785。可单独检查，也已按 #1465、#1641、#1643、#1646、#1652 顺序在隔离的 Git 索引中验证可叠加。共 26 个文件改动，涉及 25 个不同文件。没有更改远端分支、发送评论或重跑 Actions。

## 为什么 GitHub 显示失败

按作者和目标仓库检索，再用 PR 当前提交和来源分支交叉核对。每个当前提交有 40 条 pull_request 工作流，共 200 条。旧提交另有 159 条。359 条均为首次尝试、最终失败、检查作业数为零。用工作流的 check_suite_id 逐一匹配对应检查套件。

另查了 5 个当前提交的 XPU 构建、Gems、Qwen 和格式检查，及 4 个旧提交的 XPU 构建。24 个作业列表都为空，公开页面均明确标注审批到期。其余 335 条核对了状态、检查套件和时间，没有逐页归因。#1652 的早期网页快照仍显示待批，实时页面和 API 已确认到期。[GitHub 的外部贡献审批规则](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/approve-runs-from-forks)。

| PR | XPU 创建 | XPU 最后更新 | 当前 / 旧版运行数 | 已核实的当前到期页面 | 历史 | 标签成功次数 |
| --- | --- | --- | --- | --- | --- | --- |
| [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) | 11-13 14:59 | 12-13 15:01 | 40 / 40 | [构建](https://github.com/flagos-ai/FlagTree/actions/runs/43382452810) · [Gems](https://github.com/flagos-ai/FlagTree/actions/runs/43382452935) · [Qwen](https://github.com/flagos-ai/FlagTree/actions/runs/43382452750) · [格式](https://github.com/flagos-ai/FlagTree/actions/runs/43382452726) | [旧 XPU](https://github.com/flagos-ai/FlagTree/actions/runs/43365809308) | 3 |
| [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) | 11-14 08:44 | 12-14 08:46 | 40 / 0 | [构建](https://github.com/flagos-ai/FlagTree/actions/runs/43536170787) · [Gems](https://github.com/flagos-ai/FlagTree/actions/runs/43536170775) · [Qwen](https://github.com/flagos-ai/FlagTree/actions/runs/43536170723) · [格式](https://github.com/flagos-ai/FlagTree/actions/runs/43536170675) | 无 | 2 |
| [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) | 11-13 14:59 | 12-13 15:01 | 40 / 40 | [构建](https://github.com/flagos-ai/FlagTree/actions/runs/43382451802) · [Gems](https://github.com/flagos-ai/FlagTree/actions/runs/43382451951) · [Qwen](https://github.com/flagos-ai/FlagTree/actions/runs/43382451893) · [格式](https://github.com/flagos-ai/FlagTree/actions/runs/43382451678) | [旧 XPU](https://github.com/flagos-ai/FlagTree/actions/runs/43381533217) | 3 |
| [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) | 11-07 18:40 | 12-07 18:41 | 40 / 39 | [构建](https://github.com/flagos-ai/FlagTree/actions/runs/42364970130) · [Gems](https://github.com/flagos-ai/FlagTree/actions/runs/42364970116) · [Qwen](https://github.com/flagos-ai/FlagTree/actions/runs/42364970157) · [格式](https://github.com/flagos-ai/FlagTree/actions/runs/42364970042) | [旧 XPU](https://github.com/flagos-ai/FlagTree/actions/runs/40682732342) | 1 |
| [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) | 11-13 14:59 | 12-13 15:01 | 40 / 40 | [构建](https://github.com/flagos-ai/FlagTree/actions/runs/43382453908) · [Gems](https://github.com/flagos-ai/FlagTree/actions/runs/43382454254) · [Qwen](https://github.com/flagos-ai/FlagTree/actions/runs/43382454193) · [格式](https://github.com/flagos-ai/FlagTree/actions/runs/43382453696) | [旧 XPU](https://github.com/flagos-ai/FlagTree/actions/runs/43370605996) | 3 |

自动标签来自 pull_request_target，最新提交共 12 次成功。CLA 是单独的提交状态，两项都无法证明 XPU 编译完成。[审批注释与抓取时间](evidence/annotations.json) · [API 快照](evidence/github/snapshot.json) · [三方合并记录](evidence/verified.json)。

### 重新获得有效检查

1. 按原 PR 更新分支。原运行均已超过 GitHub 的普通重跑窗口。准备好修改后，可通过新的分支提交触发 synchronize，或由维护者协调重新打开原 PR 触发 reopened。仅编辑正文不会触发这两条工作流。参见 [重跑时限](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/re-run-workflows-and-jobs) · [XPU 工作流](https://github.com/flagos-ai/FlagTree/blob/c85deb785b2b99c656c77767390b72cd5871b875/.github/workflows/xpu3.6-build-and-test.yml) · [格式工作流](https://github.com/flagos-ai/FlagTree/blob/c85deb785b2b99c656c77767390b72cd5871b875/.github/workflows/code-format-check.yml)。

2. 新运行创建后，先请有写权限的维护者审核并批准外部分支工作流，再核对 XPU 单测、Gems、Qwen 与格式检查的真实作业。不要直接把过期记录标作测试失败。

3. 当前 [main 规则集](https://github.com/flagos-ai/FlagTree/rules/22902717) 列出 42 个必需状态名，包括 CLA、标签、格式和 3 个 XPU 检查。每个最新提交只观察到 CLA 和标签成功。规则还要求至少一次批准、代码负责人审核、最后一次推送获批并解决审阅线程。5 个 PR 的正式评审数均为 0。规则里的状态名与工作流数量不能一一对应。[规则快照](evidence/github/main-rule.json)。

## 本地结果和未覆盖范围

本节采用 12 月 14 日在 P800 KL3 的新回执。[复测详情](retest/%E5%A4%8D%E6%B5%8B.html) 保留单项、组合、官方原版和工作区的区别。各项下方的历史链接保留 12 月 12 日的 14 份原始回执。

![五个 PR 的复测对照](retest/复测.svg)

### F22　广播常量折叠断言　#1641

**官方原版的原始 IR 和缩减 IR 都通过输入校验，随后在共享内存分配触发 resizeSplat。单项和五项组合的两份输出 IR 均通过校验。** 在没有设备和 PyTorch 的独立进程中复现。其余四个单项版本对这两份 IR 仍失败，仅验证分配阶段。

第三方在 [Issue #1640 的评论](https://github.com/flagos-ai/FlagTree/issues/1640#issuecomment-7036237246) 中记录了原断言。

**审核建议**　优先审 #1641 的元素类型判断。保留两份 IR 和按版本区分的复现记录。

[#1640](https://github.com/flagos-ai/FlagTree/issues/1640) · [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) · [候选补丁](patches/PR-1641-F22.patch) · [原实测补丁](../../../work/2026-12-12/official-issue-pr/pr/F22.patch)

12 月 12 日历史回执　[原版 F22](evidence/p800/base/F22/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/base/F22/run.log.zst) · [原版 F22-reg](evidence/p800/base/F22-reg/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/base/F22-reg/run.log.zst) · [修正 F22](evidence/p800/fixed/F22/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F22/run.log.zst) · [修正 F22-reg](evidence/p800/fixed/F22-reg/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F22-reg/run.log.zst)

### U07　SDNN SiLU 查表　#1652

**主干缺少 tt.silu。单项和五项组合的 65,536 个 [−3,3] 样本无超差，最大绝对误差 1.54e-05。只叠加 U39 的取负改动后，32,390 项超差。** 取负从减法改为乘 −1 后，专用 SiLU 表变成上限为 0 的指数表。tl.sigmoid、乘 sigmoid、QuickGELU 在五项组合仍缺 tt.sigmoid，±40 最大绝对误差 0.00272。

12 月 12 日的 U25 历史对照中，±8 的 13,118 项通过。扩到 ±10 时有 1,528 项偏离设备 eager。

**审核建议**　保留 #1652 的 tt.silu 范围，另按 U39 跟踪乘负一的模式识别与零符号，合入前跑组合回归。

[#1651](https://github.com/flagos-ai/FlagTree/issues/1651) · [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) · [候选补丁](patches/PR-1652-U07.patch) · [原实测补丁](../../../work/2026-12-12/official-issue-pr/pr/U07.patch) · [线上版本格式差异](evidence/format/U07/head.diff) · [移植后格式差异](evidence/format/U07/port.diff)

12 月 12 日历史回执　[原版 U07](evidence/p800/base/U07/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/smoke/base/U07/run.log.zst) · [修正 U07](evidence/p800/fixed/U07/receipt.json) · [数据](evidence/p800/fixed/U07/numeric.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/smoke/fixed/U07/run.log.zst)

### N01　分组向量指数　#1646

**Add + Softmax 图回放中位数从 186.79 降至 135.83 µs，降幅 27.3%。五项组合为 136.40 µs。单项同轮 eager 为 77.31 µs。提取指令 1,138 → 242。** 每版 3 轮各 31 个样本，各轮 5 项正确性检查通过。默认 LLVM 22 opt 不识别 xpu3，XTDK LLVM 19.1.7 配套构建和 FileCheck 通过。

N01 针对 llvm.exp.v16f32。该 PR 新增的是独立 LLVM 检查目标。XPU 工作流显式执行 Python 单测，未显式调用该目标。

**审核建议**　随 #1646 提供匹配的 XTDK 插件构建命令。保留与 eager 的差距，避免把图回放写成普通 JIT 调用。

[#1645](https://github.com/flagos-ai/FlagTree/issues/1645) · [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) · [候选补丁](patches/PR-1646-N01.patch) · [原实测补丁](../../../work/2026-12-12/official-issue-pr/pr/N01.patch) · [线上版本格式差异](evidence/format/N01/head.diff) · [移植后格式差异](evidence/format/N01/port.diff)

12 月 12 日历史回执　[原版 N01](evidence/p800/base/N01/receipt.json) · [数据](evidence/p800/base/N01/result.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/base/N01/run.log.zst) · [修正 N01](evidence/p800/fixed/N01/receipt.json) · [数据](evidence/p800/fixed/N01/result.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/N01/run.log.zst)

### F21　SDNN 一维取模读取　#1465

**原版在周期 7、17、32 分别错 12、2、0 个值。单项与五项组合均归零，均通过编译 108/108、设备 24/24，三个公开示例都通过。** 候选要求读取带 x < LENGTH 前缀掩码。工作区允许本次无掩码样例，19 个输出及保护区正确，原 PR 要求拒绝的 1 项测试失败。

**审核建议**　在 #1465 保留主干的类型转换顺序。接受无掩码写法的扩展和对应测试单独审。

[#1458](https://github.com/flagos-ai/FlagTree/issues/1458) · [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) · [候选补丁](patches/PR-1465-F21.patch) · [原实测补丁](../../../work/2026-12-12/official-issue-pr/pr/F21.patch)

12 月 12 日历史回执　[原版 F21](evidence/p800/base/F21/receipt.json) · [数据](evidence/p800/base/F21/data.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/base/F21/run.log.zst) · [修正 F21](evidence/p800/fixed/F21/receipt.json) · [数据](evidence/p800/fixed/F21/data.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F21/run.log.zst) · [修正 F21-compile](evidence/p800/fixed/F21-compile/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F21-compile/run.log.zst) · [修正 F21-device](evidence/p800/fixed/F21-device/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F21-device/run.log.zst)

### F24　KL3 BF16 舍入与 NaN　#1643

**官方原版 1/9。单项和五项组合的 KL3 cluster 测试均为 9/9，覆盖 1024、2048、4096、8192 四个块大小。** SDNN 的 x × a + 1 在 a 为 2、3 时仍有 128/512、108/512 个值偏离最近偶数舍入，均与截断结果一致。

**审核建议**　按 #1643 审核两处冲突处理，保留主干的尾项索引和行窗口步长。SDNN 另跟踪。

[#1642](https://github.com/flagos-ai/FlagTree/issues/1642) · [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) · [候选补丁](patches/PR-1643-F24.patch) · [原实测补丁](../../../work/2026-12-12/official-issue-pr/pr/F24.patch) · [线上版本格式差异](evidence/format/F24/head.diff) · [移植后格式差异](evidence/format/F24/port.diff)

12 月 12 日历史回执　[原版 F24](evidence/p800/base/F24/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/base/F24/run.log.zst) · [修正 F24](evidence/p800/fixed/F24/receipt.json) · [日志](../../../work/2026-12-12/official-issue-pr/runs/matrix/fixed/F24/run.log.zst)

## 补丁和格式检查

用 GitHub 文件差异和原父提交重建了 5 个完整的 PR 文件树，全部与提交的 Git 树哈希一致，再对当前 main 做三方合并。#1465 的 compiler.py 有一处冲突，#1643 的 LoadStoreOpToLLVM.cpp 有两处。其余三项的自动合并树与实测树完全一致。GitHub 返回两项 dirty 和三项 blocked。

按仓库锁定的 YAPF 0.43.0 和 clang-format 19.1.6 对 8 个 Python 文件和 11 个 C/C++ 文件复核。其余 7 个文件不套用这两种格式化工具。原 PR 和移植版均有 7 个需调整的文件，候选版复查为零。对 Python 比较语法树，对 C++ 比较去除空白的文本。格式复核用本地 Python 3.14，线上工作流指定 3.11。已做 XPU 编译和专项设备回归。未跑全仓 pre-commit、mypy 或完整 CI。

| PR | 原分支落后提交数 | 与实测树对比 | 候选补丁 SHA-256 前 16 位 | 需调整格式的文件 |
| --- | --- | --- | --- | --- |
| [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) | 131 | 完全一致 | 3eda26c7d16ea3d2 | 无 |
| [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) | 131 | 格式已整理，实机已测 | 1539f0797201304b | test_sdnn_silu_lut.py |
| [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) | 131 | 格式已整理，实机已测 | 75585b389b788086 | VectorizedOpToLLVM.cpp, KL3GroupedExp.cpp, PassPlugin.cpp |
| [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) | 156 | 完全一致 | 8b67334947e33042 | 无 |
| [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) | 131 | 格式已整理，实机已测 | 881716e88b744e73 | LoadStoreOpToLLVM.cpp, LegalizeExternEW.cpp, test_kl3_bf16_rounding.py |

[候选树与完整哈希](evidence/prepared.json) · [格式检查明细](evidence/format.json) · [逐项 PR 更新草稿](%E6%9B%B4%E6%96%B0%E8%8D%89%E7%A8%BF.md)

## 其余本地议题

原 29 个主题含上述 5 对已提交记录、14 个候选 PR、4 个仅 Issue 草稿和 6 个补充核查。14 个候选都有 PR 草稿，其中 F17 沿用已有 #1248。合计 17 份本地 Issue 草稿。历史标题中的“仅 Issue”描述草稿类型，四项均有后续定位。

### 候选 PR　14 项

14 个独立补丁各自重建的文件树与原实测一致。组合时 U13 后必须选用 U14 的 after-U13.patch，误用独立版会在 LoadStoreOpToLLVM.cpp 第 4462 行失败。按原顺序验证的文件树为 500137a671b2。

| 编号 | 主题 | 建议 | 复核结论 | 资料 |
| --- | --- | --- | --- | --- |
| D03 | 等价启动网格重复编译 | 可独立审 | 等价网格 6/6。若采用 U33 累计补丁，避免重复加入。 | [Issue 草稿](../review-20261210/D03/issue.md) · [PR 草稿](../review-20261210/D03/pr.md) · [实测补丁](../review-20261210/D03/changes.patch) |
| U24 | 公开 FP32 exp2 拖慢 SiLU | 可独立审 | 公开 exp2 的 589,848 个 FP32 输入最大 1 ULP，分类差异 0。与 SDNN 查表分开。 | [Issue 草稿](../review-20261210/U24/issue.md) · [PR 草稿](../review-20261210/U24/pr.md) · [实测补丁](../review-20261210/U24/changes.patch) |
| M139 | 标量 FP32 erf 性能与负零 | 限定范围 | 标量 erf 已通过，SDNN 矩阵尾部 erf 和精确 GELU 仍有翻译失败。 | [Issue 草稿](../review-20261210/M139/issue.md) · [PR 草稿](../review-20261210/M139/pr.md) · [实测补丁](../review-20261210/M139/changes.patch) |
| U05 | FP32 tanh 饱和与小输入 | 可独立审 | KL3 标量和向量 tanh 边界专项 4/4。 | [Issue 草稿](../review-20261210/U05/issue.md) · [PR 草稿](../review-20261210/U05/pr.md) · [实测补丁](../review-20261210/U05/changes.patch) |
| F17 | 普通 tl.exp2 底数错误 | 沿用 #1248 | 只修 cluster 底数。SDNN 的 exp2 范围设置仍有误差，不能一并关闭。 | [PR 草稿](../review-20261210/F17/pr.md) · [实测补丁](../review-20261210/F17/changes.patch) · [#1248](https://github.com/flagos-ai/FlagTree/issues/1248) |
| U12 | SM86 兼容目标选择错误 | 配合 M156 | 两种目标入口均识别 KL3。直接 Inductor 复现 M156 时先确认目标架构。 | [Issue 草稿](../review-20261210/U12/issue.md) · [PR 草稿](../review-20261210/U12/pr.md) · [实测补丁](../review-20261210/U12/changes.patch) |
| U13 | 核内构造 BF16 描述符 | 先审 U13 | 核内 BF16 描述符 2 组通过。与 U38 的宿主描述符区分。 | [Issue 草稿](../review-20261210/U13/issue.md) · [PR 草稿](../review-20261210/U13/pr.md) · [实测补丁](../review-20261210/U13/changes.patch) |
| U14 | TLE 的 BF16 全局指针读写 | 依赖 U13 | 单独用 changes.patch。接在 U13 后须用 after-U13.patch。8 个设备与 11 个编译检查通过，旧 mixed-output.ttir 第 64 行仍被拒绝。 | [Issue 草稿](../review-20261210/U14/issue.md) · [PR 草稿](../review-20261210/U14/pr.md) · [实测补丁](../review-20261210/U14/changes.patch) · [接 U13 后](../review-20261210/U14/after-U13.patch) |
| U27a | 三级流水的缓冲区地址空间 | 可独立审 | 3 档流水与 2 种列宽，6/6。 | [Issue 草稿](../review-20261210/U27a/issue.md) · [PR 草稿](../review-20261210/U27a/pr.md) · [实测补丁](../review-20261210/U27a/changes.patch) |
| M09 | 长内核名导致编译或发射失败 | 可独立审 | 长短内核名共 3 种配置编译及写回通过。 | [Issue 草稿](../review-20261210/M09/issue.md) · [PR 草稿](../review-20261210/M09/pr.md) · [实测补丁](../review-20261210/M09/changes.patch) |
| U20 | LayerNorm 教程高偏置失准 | 限定范围 | 教程前向中心化后 191 个超差归零。F28、M148 和 SDK 各有独立结论。 | [Issue 草稿](../review-20261210/U20/issue.md) · [PR 草稿](../review-20261210/U20/pr.md) · [实测补丁](../review-20261210/U20/changes.patch) |
| U26e | 普通与 TLE 逐列归约 | 限定范围 | 普通列归约、TLE 与暂存空间共 144 项。不覆盖带嵌套分支的 Welford。 | [Issue 草稿](../review-20261210/U26e/issue.md) · [PR 草稿](../review-20261210/U26e/pr.md) · [实测补丁](../review-20261210/U26e/changes.patch) |
| U26b | 本地内存逐元素掩码读取 | 限定范围 | 局部读取和行和 13/13。U26d 的独立全局地址夹紧仍待查。 | [Issue 草稿](../review-20261210/U26b/issue.md) · [PR 草稿](../review-20261210/U26b/pr.md) · [实测补丁](../review-20261210/U26b/changes.patch) |
| U26c | 短 DMA 的尾部填充 | 可独立审 | 短 DMA 尾部零填充与 NaN 填充 29/29，未扩大到其他描述符路径。 | [Issue 草稿](../review-20261210/U26c/issue.md) · [PR 草稿](../review-20261210/U26c/pr.md) · [实测补丁](../review-20261210/U26c/changes.patch) |

### 仅 Issue　4 项

| 编号 | 主题 | 建议 | 复核结论 | 资料 |
| --- | --- | --- | --- | --- |
| U06 | 多行仿射 LayerNorm 错值 | 保留反例 | 按消费者调整行距并逐行取分母，原例超差降至 0。R=1 和均值乘倒数仍错。 | [Issue 草稿](../review-20261210/U06/issue.md) · [根因](../review-20261212/%E6%A0%B9%E5%9B%A0%E5%AE%9A%E4%BD%8D.html) |
| U08a | 在线 Softmax 分母的布局冲突 | 整理候选 | CoreTiling 从输出指针补追索引，原始 IR 通过，等价 4、8、16 行内核写回正确。 | [Issue 草稿](../review-20261210/U08a/issue.md) · [根因](../review-20261212/%E6%A0%B9%E5%9B%A0%E5%AE%9A%E4%BD%8D.html) |
| U29c | SDNN 归一化缺少 rsqrt 符号 | 拆分两因 | 换库只修 math_rsqrt 链接，另修行运算后原式 0/524,288 超差。 | [Issue 草稿](../review-20261210/U29c/issue.md) · [根因](../review-20261212/%E6%A0%B9%E5%9B%A0%E5%AE%9A%E4%BD%8D.html) |
| U19 | 独立 FP32 sigmoid 耗时 | 保留性能差距 | U33 至 U42 累计复核各 393 对，官方加补丁比旧 JIT 省 1.639 µs，仍慢于 eager 3.040 µs。U39 仍有极端位型差异。 | [Issue 草稿](../review-20261210/U19/issue.md) · [发射复测](../review-20261212/U38-U42.html) |

### 补充核查　6 项

| 编号 | 主题 | 建议 | 复核结论 | 资料 |
| --- | --- | --- | --- | --- |
| U16 | XPU DSA 缺少 local_ptr | 已有讨论 | 可在 #1111 补充 XPU DSA 缺失 local_ptr 的证据。 | [跟帖草稿](../review-20261210/U16/comment.md) · [#1111](https://github.com/flagos-ai/FlagTree/issues/1111) |
| U09 | 已合并的条件分支修复 | 已合并 #1797 | 原例 6/6。20 项组合 3/3，追加 5 项后 3/3 在 UnrollControl 失败，单独跟踪组合回退。 | [跟帖草稿](../review-20261210/U09/comment.md) · [#1797](https://github.com/flagos-ai/FlagTree/pull/1797) |
| F20 | 编译错误误报资源耗尽 | 已合并 #1709 | 3 组输入通过，混合输出仍准确报告 tt.store 类型错误。避免重复提 PR。 | [#1709](https://github.com/flagos-ai/FlagTree/pull/1709) |
| N04 | LLVM 19 链接器打包 | 撤回旧补丁 | 官方组件两种收集顺序均包含链接器，原生 tle.raw 8/8。 | 见复核结论 |
| M58 | 不对齐周期掩码的 DMA 搬运 | 分开计时 | 原审核的 DMA 例仅编译。后续 F06 路由实测限于各自候选，未据此主张整模提速。 | [组合复查](../../../work/2026-12-12/f06-limit-audit/device12/README.md) |
| D05 | 窄块写出逻辑范围 | 保留独立修复 | 关联 #1962 的窄块样本。#1954 的相邻改动仍多写 192 项，本地 D05 降至 0，测试 4/4。 | [D05 补丁](../../../work/2026-12-12/official-issue-pr/pr/D05.patch) · [#1962](https://github.com/flagos-ai/FlagTree/issues/1962) · [#1954](https://github.com/flagos-ai/FlagTree/pull/1954) |

## 最新索引补充

本地问题索引共 296 条，以下 8 组为后续补充，部分与原审核主题交叉。M156、D05、F38 的独立补丁均可应用到本次主干，按此顺序接到本次 5 份候选之后也通过文本应用检查。未对这个新组合做设备验收。

| 编号 | 范围 | 归属 | 结论 | 资料 |
| --- | --- | --- | --- | --- |
| M156 | GM2LM 跨行取址 | 优先独立审 | 未知行距使物理偏移被按逻辑列宽向下取整。直接核 24/40 组失败降至 0，三精度 120/120。修正目标后 Inductor 18/18。仅用带测试的官方补丁。 | [记录](../../../work/2026-12-12/f06-limit-audit/device12/README.md) · [带测试的官方补丁](../../../work/2026-12-12/f06-limit-audit/device12/M156-official-with-test.diff) |
| M158 · M159 | 掩码平均池化 | 另列原生问题 | 短序列 XBLOCK 128 有静默错值，长序列在 UnrollControl 拒绝切片。F06 FP32 已规避，底层与长序列 FP16 仍需处理。 | [索引](../../FlagTree%E9%97%AE%E9%A2%98%E4%BF%AE%E5%A4%8D%E7%B4%A2%E5%BC%95.html) |
| N14 · N16 | LayerNorm 分行与方差 | 本地回归 | 12 月 14 日工作区对 BF16 打包和 FP32 方差做了调整，21 项回归通过。发布包和整模未由该算子试验验收。 | [记录](../../../work/2026-12-14/layernorm-align-gpu-perf/n16-report.md) |
| F28 · M148 | F06 分块 Welford | 区分 SDK | FP32 正规正 ε 的局部路径，348 组通过，18 条子图路径超差 47/108 → 0/108。SDK 高偏置相消仍保留。 | [记录](../../../work/2026-12-12/f06-limit-audit/next-guards/README.md) |
| F38 | 静态发射包装器 | 单列 ABI | 接口不在最初的 25 项包。单输出二维包装器实测命中 1,928 次，缺少接口时保留回退。 | [记录](../../../work/2026-12-12/f06-limit-audit/device19/README.md) · [增量](../../../work/2026-12-12/f06-limit-audit/device19/F38-official.diff) |
| M157 | 57 项检查点 | F06 侧 | 11 项局部放宽、43 项补齐覆盖、1 项预算可调，保留第 37 和 49 项。M157 修正标量辅助函数的按名缓存。 | [记录](../../../work/2026-12-12/f06-limit-audit/device12/all57.csv) |
| U33–U42 | JIT、描述符与常量 | 本地累计 | 三个构建的 184、116、227 项范围重叠。U41 为本地补齐上游功能。U39 的极端位型仍有差异，F24 的 BF16 舍入问题单列。 | [记录](../review-20261212/U38-U42.html) |
| M160 | AraGemma FP16 溢出 | 不并入 F24 | 12 月 14 日补测定位到模型内部残差超出 FP16 表示范围。FP32 的波动尚不能归到同一原因。 | [记录](../../../work/2026-12-14/f06-retest-749/supp-results.md) |

[最新回读](evidence/github/final-read.json) · [索引摘录](evidence/local-index.json) · [补丁顺序与实测回执摘要](evidence/backlog.json) · [上轮审核](../review-20261212/%E5%AE%A1%E6%A0%B8.html) · [完整问题索引](../../FlagTree%E9%97%AE%E9%A2%98%E4%BF%AE%E5%A4%8D%E7%B4%A2%E5%BC%95.html)
