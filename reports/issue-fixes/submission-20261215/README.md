# FlagTree Issue 与 PR 提交清单

2026-12-15 13:11 北京时间 · [flagos-ai/FlagTree](https://github.com/flagos-ai/FlagTree) · [官方 main c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · [打开筛选与复制页面](index.html) · [提交清单 CSV](submission.csv)

**首批建议 D03、U05、U24、U13。** 这四项有独立复现、明确的修复前后对照及可直接应用的补丁。U13 为后续 U14 提供核内描述符转换。已有 5 对 Issue 和 PR 沿用原帖，等待维护者批准工作流和评审。本次仅准备材料，未向 GitHub 写入。

![31 个主题及提交安排](summary.png)

本轮从 12 月 12 日的 29 个审核主题出发，更新 5 个已发 PR，加入 M124 与 M128 / U26d 两项。U26f、U26g 归 U26e。17 份新 Issue 正文来自 13 个配对主题和 4 个单独报障。F17 复用 #1248，因此候选 PR 共 14 份。另有 2 份跟帖。

| 资料 | 范围 |
|---|---|
| [全仓开放清单](github-open.csv) | 137 个 Issue、161 个 PR，含 39 个草稿 PR。按创建日期分页，用编号去重，已与 GitHub 搜索计数核对。含 f-zhaoweiming 的 5 对。 |
| [本地问题索引摘录](local-index.csv) | 342 条查询记录，含历史、绕行与环境记录。只将有本轮审阅材料的主题列入本清单。 |
| [另库与厂商](other-targets.csv) | FlagGems D06、SDK01–11、M75 与 XDNN LayerNorm。列出原项目路径，厂商草案单独交付。 |
| [版本、合并与日志哈希](evidence/overview.json) · [结果摘录](evidence/retest.json) | 12 月 12 日逐条回读 85 条运行日志并匹配原始 SHA-256。日志含基线反例，哈希相符只表示原始内容一致。 |
| [20 个检查](workflows.csv) · [分组材料](submission.json) | 工作流按提交 SHA 核对。单项状态读取时间见 CSV。 |

## 已发布的 5 对

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| F21 | SDNN 一维取模与跨行读取 | 231/231　无掩码取模与跨行升精度用例通过。预编译对象更新后还需复核。 | 待维护者批准 CI 和评审。8a78ee595 无文本冲突。 | [Issue #1458](https://github.com/flagos-ai/FlagTree/issues/1458) · [PR #1465](https://github.com/flagos-ai/FlagTree/pull/1465) · [已发补丁](published/F21.patch) |
| F22 | 广播常量折叠断言 | 1/1　主机编译检查。两份 IR 均通过分配和校验。 | 待维护者批准 CI 和评审。61e442f44 无文本冲突。 | [Issue #1640](https://github.com/flagos-ai/FlagTree/issues/1640) · [PR #1641](https://github.com/flagos-ai/FlagTree/pull/1641) · [已发补丁](published/F22.patch) |
| F24 | KL3 BF16 舍入与 NaN | 59/59　另测快速写回 9 项通过。合入后切换 F17 增量，M124 需移植。 | 待维护者批准 CI 和评审。725fa477f 无文本冲突。 | [Issue #1642](https://github.com/flagos-ai/FlagTree/issues/1642) · [PR #1643](https://github.com/flagos-ai/FlagTree/pull/1643) · [已发补丁](published/F24.patch) |
| N01 | KL3 分组向量指数 | 2/2　Add + Softmax 图回放 186.64 → 115.66 µs，同轮 eager 77.34 µs。 | 待维护者批准 CI 和评审。3fb6727d5 无文本冲突。 | [Issue #1645](https://github.com/flagos-ai/FlagTree/issues/1645) · [PR #1646](https://github.com/flagos-ai/FlagTree/pull/1646) · [已发补丁](published/N01.patch) |
| U07 | SiLU 查表与宽区间精度 | 35/35　±40 范围的 65,536 个 FP32 输入最大绝对差 1.967 × 10⁻⁵。 | 待维护者批准 CI 和评审。bca71916c 无文本冲突。 | [Issue #1651](https://github.com/flagos-ai/FlagTree/issues/1651) · [PR #1652](https://github.com/flagos-ai/FlagTree/pull/1652) · [已发补丁](published/U07.patch) |

5 个 PR 均开放、未合并，正式评审记录均为 0。GitHub 返回的目标版本为 `6380a8882`，在 `c4133920e` 上另做三方合并检查，5 个提交均无文本冲突。XPU 构建、Gems、Qwen 和格式检查全部为 `action_required`，即等待批准。可在 [工作流表](workflows.csv) 逐项打开运行页。

12 月 15 日 [6380a8882](https://github.com/flagos-ai/FlagTree/commit/6380a8882c7baf29e932801a9e908a67c31c53d0) 的组合套件为 328/328。各单项合计覆盖同一套用例，F22 为主机检查。没有重复累计。原回执从项目根读取 `work/2026-12-15/github-compat/README.md`。

## 14 份候选 PR

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| D03 | 等价启动网格重复编译 | 缓存项保持为 1，6/6 通过。 | 先提。等价回调共用编译缓存，维度变化仍区分。 | [Issue](drafts/D03/issue.md) · [PR](drafts/D03/pr.md) · [补丁](drafts/D03/changes.patch) · [复现包](drafts/D03/D03-repro.zip) |
| U24 | 公开 FP32 exp2 拖慢 SiLU | 中位数 0.796 ms，20/20 对更快，分类错误归零。 | 先提。公开设备库入口与 F17 的 cluster 降层分开。 | [Issue](drafts/U24/issue.md) · [PR](drafts/U24/pr.md) · [补丁](drafts/U24/changes.patch) · [复现包](drafts/U24/U24-repro.zip) |
| M139 | 标量 FP32 erf 性能与负零 | 中位数 271.00 µs，20/20 对更快，保留负零。 | 需评审误差取舍。最大绝对误差 3.03×10⁻⁷ → 4.49×10⁻⁷。 | [Issue](drafts/M139/issue.md) · [PR](drafts/M139/pr.md) · [补丁](drafts/M139/changes.patch) · [复现包](drafts/M139/M139-repro.zip) |
| U05 | FP32 tanh 饱和与小输入 | 4/4 通过，每条路径覆盖 91,136 个 FP32 输入。 | 先提。覆盖标量和向量的饱和、极小值及带符号零。 | [Issue](drafts/U05/issue.md) · [PR](drafts/U05/pr.md) · [补丁](drafts/U05/changes.patch) · [复现包](drafts/U05/U05-repro.zip) |
| F17 | 普通 tl.exp2 底数错误 | 结果为 8，块长 256、8192 均通过。 | 沿用 #1248，只改底数。#1643 已在基线时改用兼容增量。 | [Issue #1248](https://github.com/flagos-ai/FlagTree/issues/1248) · [PR](drafts/F17/pr.md) · [补丁](drafts/F17/changes.patch) · [#1643 后](variants/F17-after-1643.patch) · [复现包](drafts/F17/F17-repro.zip) |
| U12 | SM86 兼容目标选择错误 | 两种入口均解析为 KL3，结果均为 561。 | 只核对可见 KL3 设备的 SM86 兼容入口。 | [Issue](drafts/U12/issue.md) · [PR](drafts/U12/pr.md) · [补丁](drafts/U12/changes.patch) · [复现包](drafts/U12/U12-repro.zip) |
| U13 | 核内构造 BF16 描述符 | 15×128 目标区域逐项一致，区域外哨兵完好。 | 先提。U14 依赖这里的核内描述符转换。 | [Issue](drafts/U13/issue.md) · [PR](drafts/U13/pr.md) · [补丁](drafts/U13/changes.patch) · [复现包](drafts/U13/U13-repro.zip) |
| U14 | TLE 的 BF16 全局指针读写 | 8/8 通过，另有 11 项编译条件检查通过。 | 基于 U13 的增量。独立补丁仍有历史混合输出反例，累计版另验。 | [Issue](drafts/U14/issue.md) · [PR](drafts/U14/pr.md) · [增量](drafts/U14/after-U13.patch) · [复现包](drafts/U14/U14-repro.zip) |
| U27a | 三级流水的缓冲区地址空间 | 6/6 通过，每组 64 个行和均正确。 | 按 FP32 的 32/64 B、1 到 3 级流水验证。 | [Issue](drafts/U27a/issue.md) · [PR](drafts/U27a/pr.md) · [补丁](drafts/U27a/changes.patch) · [复现包](drafts/U27a/U27a-repro.zip) |
| M09 | 长内核名导致编译或发射失败 | 3/3 编译并发射，每个内核 128 项全对。 | 缩短长符号，保留原名。与 #1643 都修改 triton_xpu.cc，组合时先叠 #1643。 | [Issue](drafts/M09/issue.md) · [PR](drafts/M09/pr.md) · [补丁](drafts/M09/changes.patch) · [复现包](drafts/M09/M09-repro.zip) |
| U20 | LayerNorm 教程高偏置失准 | 中心化后 0 个超差，随机仿射前后均为 0。 | 仅教程前向，反向和厂商原生 LayerNorm 单列。 | [Issue](drafts/U20/issue.md) · [PR](drafts/U20/pr.md) · [补丁](drafts/U20/changes.patch) · [复现包](drafts/U20/U20-repro.zip) |
| U26e | 普通与 TLE 逐列归约 | 131,072 个列和全对，无输入或哨兵变化。普通 48/48、TLE 90/90、缓存检查 6/6。 | 包含 U26f、U26g，合计 144 项。嵌套 Welford 另查。 | [Issue](drafts/U26e/issue.md) · [PR](drafts/U26e/pr.md) · [补丁](drafts/U26e/changes.patch) · [复现包](drafts/U26e/U26e-repro.zip) |
| U26b | 本地内存逐元素掩码读取 | 13/13 通过，其中原例 8 种组合均为 0 错行。 | 私有本地内存的掩码读取。全局到本地的谓词搬运另看 #1720。 | [Issue](drafts/U26b/issue.md) · [PR](drafts/U26b/pr.md) · [补丁](drafts/U26b/changes.patch) · [复现包](drafts/U26b/U26b-repro.zip) |
| U26c | 短 DMA 的尾部填充 | 两种精度均为 0 错行，29/29 通过。 | 主机描述符的零和 NaN 尾部填充。大形状单列。 | [Issue](drafts/U26c/issue.md) · [PR](drafts/U26c/pr.md) · [补丁](drafts/U26c/changes.patch) · [复现包](drafts/U26c/U26c-repro.zip) |

## 4 份仅 Issue 的草稿

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| U06 | 多行仿射 LayerNorm 错值 | 原始 SDNN 最大差 11.80043，独立诊断修正后 1.91×10⁻⁶。 | 仅报问题。后续累计构建通过仿射回归，独立补丁尚未覆盖全部变体。 | [Issue](drafts/U06/issue.md) · [复现包](drafts/U06/U06-repro.zip) |
| U08a | 在线 Softmax 地址布局 | 原始 IR 在 tt.addptr 失败。追踪行索引后 4、8、16 行对照通过。 | 需跟踪行索引传播。单补布局转换仍改写保护位。 | [Issue](drafts/U08a/issue.md) · [复现包](drafts/U08a/U08a-repro.zip) |
| U29c | SDNN 归一化链接及错值 | 原式缺 math_rsqrt。修库并改行缓冲后 0/524,288 超差。 | 缺库和行广播分别验证。换库后原式仍有 456,257 项超差。 | [Issue](drafts/U29c/issue.md) · [复现包](drafts/U29c/U29c-repro.zip) |
| U19 | 独立 FP32 sigmoid 耗时 | 419 万元素的含 JIT 调用中位数 91.21 → 65.49 µs。 | 性能议题。含 JIT 优化后 65.49 µs，同轮 eager 60.15 µs。 | [Issue](drafts/U19/issue.md) · [复现包](drafts/U19/U19-repro.zip) |

## 2 份已有讨论的跟帖

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| U16 | XPU DSA 的 local_ptr 导出 | 已测构建的 DSA 命名空间缺少 local_ptr。 | 在 #1111 补 XPU DSA 接口范围。 | [Issue #1111](https://github.com/flagos-ai/FlagTree/issues/1111) · [跟帖](drafts/U16/comment.md) · [复现包](drafts/U16/U16-repro.zip) |
| U09 | 条件分支布局 | 3 份原始与 3 份交换分支 TTIR，6/6 通过。 | 在已合并的 #1797 补完整网格复测，不重开 PR。 | [PR #1797](https://github.com/flagos-ai/FlagTree/pull/1797) · [跟帖](drafts/U09/comment.md) · [复现包](drafts/U09/U09-repro.zip) |

## 3 份暂缓材料

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| M124 | 多行 Softmax 标量写回 | 3 份输入 × 3 条编译路径通过地址范围检查，三精度编译 6/6。 | 新镜像待设备复核。与 #1643 的读写步幅修改有冲突，暂留独立补丁。 | [问题底稿](hold/M124/issue.md) · [修订底稿](hold/M124/pr.md) · [待复核补丁](hold/M124/review.patch) |
| M128 | 掩码跨列读取与 U26d | 固定 M124 的旧版组合基础用例 42/42。jointC 的 5 组设备任务均待核。 | 与 #1720、#1954 的谓词搬运重叠。旧版扩展 27 项失败，先核对本地步幅与填充值。 | [PR #1720](https://github.com/flagos-ai/FlagTree/pull/1720) · [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) · [问题底稿](hold/M128/issue.md) · [修订底稿](hold/M128/pr.md) · [差异说明](hold/M128/comment.md) · [待复核补丁](hold/M128/review.patch) |
| D05 | 窄块额外写入 | 8×8 块多写 192 → 0，窄块 1/4 → 4/4。与 #1954 单独对照。 | 独立跟踪窄块多写。未复现 #1962 的编译错误，不能据此关闭原帖。 | [Issue #1962](https://github.com/flagos-ai/FlagTree/issues/1962) · [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) · [问题底稿](hold/D05/issue.md) · [修订底稿](hold/D05/pr.md) · [待复核补丁](hold/D05/review.patch) |

[M124 和 M128 设备复测进度](evidence/jointC.json) · [旧版 42 项对照](evidence/previous-mask.json)。M128 在旧组合中通过基础 42 项，扩展 27 项仍失败。#1720 与 #1954 都处理谓词为假的搬运，本地还涉及实际步幅。没有在这两个 PR 的提交上跑扩展用例，不能把本地结果归给它们。D05 的额外写入独立于 #1962 的编译报错。

## 3 项不新提

| 编号 | 主题 | 验证结果 | 提交说明 | 材料 |
|---|---|---|---|---|
| F20 | 资源耗尽误报 | 4 份 TTIR 无误报，3 份通过，1 份按预期拒绝。 | #1709 已合并。原始混合输出应保留真实类型错误。 | [PR #1709](https://github.com/flagos-ai/FlagTree/pull/1709) |
| N04 | LLVM 19 链接器打包 | 4 组 wheel 收集实验均找到链接器。 | 两类收集时序都包含 LLVM 19 链接器，维持撤回。 | — |
| M58 | 不对齐周期掩码 DMA | 官方路径生成 8,728 字节设备程序。 | 当前移植仅有编译记录，缺同版隔离计时。 | — |

## 使用方法

1. 打开 [离线清单](index.html)，按主题复制标题与正文。每个主题的 `titles.json` 存标题，`issue.md`、`pr.md`、`comment.md` 存正文，复现 ZIP 可独立使用。全包供内部核对，只取对应主题的复现附件。新 Issue 取得编号后，可在预览框内填入编号生成 `Refs #编号`。F17 已关联 #1248，只覆盖底数问题。
2. 每项以干净的官方主干为起点，按主题建独立分支并使用对应补丁。U14 从已含 U13 的版本起步，应用 `after-U13.patch`。每次发布前核对目标分支和关联 Issue。已有 5 份 PR 的补丁在 `published/` 供核对。
3. 批量复核可使用 [main 顺序](main.series) 或 [已有 5 份修订的顺序](after-five.series)，两个文件的路径均相对本包根目录。第二份将 F17 替换为 [兼容增量](variants/F17-after-1643.patch)，两版 F17 选其一。组合先叠 #1643，再叠 M09。暂缓区不在两个序列中。

| 检查起点 | 结果 | 证据范围 |
|---|---|---|
| 12 月 12 日 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875) | 14 项重建的 Git 树与原组合相同。9 组 pytest 共 219 项通过，另核对 6 份探针 | 复用该日 P800 KL3 回执。U14 增量与 U13 叠加后，较 U14 单项验证版仅多 U13 的描述符测试。 |
| `c4133920e` | 13 项可单独应用。U14 在 U13 后通过。按顺序 14 项共改 36 个文件 | 补丁涉及的基线文件与实测版逐字节相同。应用后相关文件也与 12 月 12 日组合一致。 |
| `c4133920e` + 已开 5 份 PR | F17 原补丁与 #1643 修改同一注册位置。兼容增量保留两条规则，5 + 14 合计 67 个文件 | 两套组合均通过 `git diff --check` 和改动 Python 文件的语法检查。兼容增量与 19 项组合尚未编译或跑卡。 |

本次复核覆盖补丁应用、Git 树、Python 语法、原回执与 GitHub 状态。没有重跑 P800、上游 CI 或 749 个整模评测，未调整任务得分及失败清单。历史实测版本与本次静态核对版本分列。原始证据路径保留相对项目根的逻辑名称。
