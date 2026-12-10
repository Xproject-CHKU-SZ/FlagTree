# FlagTree 官方提交审核 · 2026-12-10

| 类别 | 主题 | 新 Issue | 新 PR |
| --- | ---: | ---: | ---: |
| 性能优化（含编译缓存） | 4 | 4 | 3 |
| 错误修复（含编译与兼容性） | 14 | 13 | 11 |
| **合计** | **18** | **17** | **14** |

官方 main 为 `62a0f6c04`。表中引用 P800 卡 4、5、6 的算子、编译及设备计时回执。卡 7 已跳过。U24 同时修正正溢出，按性能优化计一次。F17 沿用官方 #1248，只新提 PR。[官方基线](https://github.com/flagos-ai/FlagTree/commit/62a0f6c04a956e8a34265c917e42db5358288aa1) · [上游查重记录](current/submission-status.json) · [51 页图解与实测审核册](图解审核册.pdf)

Issue 使用中文标题与正文，PR 使用英文改动说明和实测对照表。每行可打开问题与方案图解、草稿和原始回执。14 份 PR 另附修复前后实测表和结果图，数据来自 12 月 10 日归档的设备运行。[结果图来源、原始输出与 SHA-256](current/pr-result-sources.json)

**提交顺序**　F17 直接关联官方 #1248，只覆盖指数底数错误。其余 13 份 PR 的首行各留了带本条编号的 Issue 链接占位。审核通过后先创建对应 Issue，把官方链接填入 PR，再上传本条结果图和草稿链接的复现附件，将本地链接换成 GitHub 返回的地址。U14 的 PR 建在 U13 的分支上。[官方 #1248](https://github.com/flagos-ai/FlagTree/issues/1248) · [各草稿的官方提交标题](titles.json)

U24、U26b、U26c、U26e 的提交附件用 `/p800-work/` 表示机器上的工作目录。原始日志和对照哈希保存在各条的完整回执包与附件清单中。

## 性能优化 · 4 份新 Issue，3 份新 PR

| 主题 | P800 复测结果 | 图解与结果图 | 草稿 | 原始回执 |
| --- | --- | --- | --- | --- |
| **D03** 等价启动网格重复编译 | 8 次等价 grid 预热，缓存项由最多 5 个降至 1 个。实际发射和 6 项缓存回归通过。 | [图 2/3](图解/D03.png) · [实测结果图](D03/D03-results.png) | [Issue](D03/issue.md) · [PR](D03/pr.md) · [补丁](D03/changes.patch) | [缓存](current/candidate/D03-detail/probe.json) · [回归](current/candidate/D03-reg/log.txt) · [复现包](D03/D03-repro.zip) |
| **U24** 公开 FP32 exp2 拖慢 SiLU | 20 对设备计时，SiLU 中位数 15.582 → 0.797 ms。589,848 个 FP32 输入中，分类错误 9,218 → 0，有限值最大误差 1 ULP。 | [图 4/5](图解/U24.png) · [实测结果图](U24/U24-results.png) | [Issue](U24/issue.md) · [PR](U24/pr.md) · [补丁](U24/changes.patch) | [原版](current/coverage/U24/base/results.json) · [对照](current/coverage/U24/candidate/results.json) · [提交附件](U24/upstream/U24-repro.zip) · [完整回执包](U24/U24-repro.zip) |
| **U19** 独立 FP32 sigmoid 慢于 eager | 4,194,304 个元素、16 组交错计时，Triton 112.05 µs，Torch eager 74.93 µs，最大绝对差为 0。提速实现待验证。 | [图 6](图解/U19.png) | [Issue](U19/issue.md)（仅 Issue） | [对照](current/base/U19/probe.json) · [复现包](U19/U19-repro.zip) |
| **M139** 标量 FP32 erf 的软件双精度除法 | 65,536 个输入，设备中位数 324.75 → 278.61 µs，缩短 14.21%，20/20 对均更快。特殊值边界回归通过。 | [图 7/8](图解/M139.png) · [实测结果图](M139/M139-results.png) | [Issue](M139/issue.md) · [PR](M139/pr.md) · [补丁](M139/changes.patch) | [计时](current/base/M139-pair/probe.json) · [边界](current/candidate/M139/log.txt) · [复现包](M139/M139-repro.zip) |

## 错误修复 · 13 份新 Issue，11 份新 PR

| 主题 | P800 复测结果 | 图解与结果图 | 草稿 | 原始回执 |
| --- | --- | --- | --- | --- |
| **U05** tanh 饱和、带符号零和小输入 | 普通与 TLE 共 4 条路径，每条 91,136 个 FP32 输入。原严格回归 1/4 → 4/4，扩展边界 0/4 → 4/4。 | [图 9/10](图解/U05.png) · [实测结果图](U05/U05-results.png) | [Issue](U05/issue.md) · [PR](U05/pr.md) · [补丁](U05/changes.patch) | [对照](current/coverage/U05/summary.json) · [复现包](U05/U05-repro.zip) |
| **F17** 普通 tl.exp2 底数错误 | exp2(3) 由 20.085537 修正为 8。分块 256 和 8192 的数值回归 0/2 → 2/2，两组在当前基线都能编译。 | [图 11](图解/F17.png) · [实测结果图](F17/F17-results.png) | [已有 #1248](https://github.com/flagos-ai/FlagTree/issues/1248) · [PR](F17/pr.md) · [补丁](F17/changes.patch) | [原版](current/base/F17/log.txt) · [补丁](current/candidate/F17-reg/log.txt) · [复现包](F17/F17-repro.zip) |
| **U12** 显式 SM86 兼容目标选错后端 | 官方版显式目标编译失败。修复后显式 SM86 与原生 KL3 在同一 P800 上均得到 561。 | [图 12/13](图解/U12.png) · [实测结果图](U12/U12-results.png) | [Issue](U12/issue.md) · [PR](U12/pr.md) · [补丁](U12/changes.patch) | [原版](current/base/U12/probe.json) · [补丁](current/candidate/U12/probe.json) · [复现包](U12/U12-repro.zip) |
| **U13** 核内 BF16 描述符转换失败 | 官方版编译失败。补丁后带行距复制通过，15×128 目标区逐位正确，区外哨兵完好。 | [图 14/15](图解/U13.png) · [实测结果图](U13/U13-results.png) | [Issue](U13/issue.md) · [PR](U13/pr.md) · [补丁](U13/changes.patch) | [原版](current/base/U13/probe.json) · [补丁](current/candidate/U13/probe.json) · [复现包](U13/U13-repro.zip) |
| **U27a** 三级流水缓冲指针地址空间错误 | 每核 32/64 B 和 1/2/3 级流水共 6 组。原版仅 32 B、三级失败，补丁后 6/6 行和正确。 | [图 16/17](图解/U27a.png) · [实测结果图](U27a/U27a-results.png) | [Issue](U27a/issue.md) · [PR](U27a/pr.md) · [补丁](U27a/changes.patch) | [原版](current/base/U27a/probe.json) · [补丁](current/candidate/U27a/probe.json) · [复现包](U27a/U27a-repro.zip) |
| **M09** 长内核入口名导致编译或发射失败 | 测试 12、228、287 字符的入口名，由 1/3 → 3/3 成功发射，每个内核 128 个输出全对。 | [图 18/19](图解/M09.png) · [实测结果图](M09/M09-results.png) | [Issue](M09/issue.md) · [PR](M09/pr.md) · [补丁](M09/changes.patch) | [原版](current/base/M09-detail/probe.json) · [补丁](current/candidate/M09-detail/probe.json) · [复现包](M09/M09-repro.zip) |
| **U20** 教程 LayerNorm 前向在高偏置下失准 | 同输入替换前向公式。单位仿射 524,288 个输出中超差 191 → 0，随机仿射前后均为 0。 | [图 20/21](图解/U20.png) · [实测结果图](U20/U20-results.png) | [Issue](U20/issue.md) · [PR](U20/pr.md) · [补丁](U20/changes.patch) | [对照](current/base/U20/probe.json) · [复现包](U20/U20-repro.zip) |
| **U26e** 普通与 TLE 逐列归约 | 普通 8×1024 由编译失败到 131,072 个列和全对。卡 4、6 同机码同输入逐字节一致，卡 6 冷缓存 144/144，含 48 项普通归约和 90 项 TLE。 | [图 22/23](图解/U26e.png) · [实测结果图](U26e/U26e-results.png) | [Issue](U26e/issue.md) · [PR](U26e/pr.md) · [补丁](U26e/changes.patch) | [原例](current/coverage/U26e/ordinary-axis0/README.md) · [换卡对照](current/coverage/U26e/ordinary-axis0/card-comparison/summary.json) · [提交附件](U26e/upstream/U26e-repro.zip) · [完整回执包](U26e/U26e-repro.zip) |
| **U14** TLE 连续 BF16 全局指针读写 | 原形状通过 1/4。补丁在两种形状通过 8/8，327,680 个输出零超差，输入和哨兵完好。另验 11 项编译条件。 | [图 24/25](图解/U14.png) · [实测结果图](U14/U14-results.png) | [Issue](U14/issue.md) · [PR](U14/pr.md) · [补丁](U14/changes.patch) | [对照](current/coverage/U14/final/summary.json) · [复现包](U14/U14-repro.zip) |
| **U26b** 私有本地内存的逐元素掩码读取 | 掩码、非零回填与哨兵 12/12 通过。原例 8 种组合在补丁后均为 0 错行。 | [图 26/27](图解/U26b.png) · [实测结果图](U26b/U26b-results.png) | [Issue](U26b/issue.md) · [PR](U26b/pr.md) · [补丁](U26b/changes.patch) | [原版](current/coverage/U26b/base/results.json) · [补丁](current/coverage/U26b/candidate/pytest.log) · [原例](current/coverage/U26b/candidate/results.json) · [提交附件](U26b/upstream/U26b-repro.zip) · [完整回执包](U26b/U26b-repro.zip) |
| **U26c** 短 DMA 未用零或 NaN 填满尾部 | 卡 4 独立复核 600×40,999 原例，FP16、BF16 各自错行 600 → 0。填充回归 7/29 → 29/29，两版输出哨兵均完好。 | [图 28/29](图解/U26c.png) · [实测结果图](U26c/U26c-results.png) | [Issue](U26c/issue.md) · [PR](U26c/pr.md) · [补丁](U26c/changes.patch) | [卡 4 对照](current/coverage/U26c/card4/summary.json) · [卡 6 组合](current/coverage/combined-axis0/pytest.log) · [提交附件](U26c/upstream/U26c-repro.zip) · [完整回执包](U26c/U26c-repro.zip) |
| **U06** SDNN 多行仿射 LayerNorm 错值 | 同输入对照 P800 eager FP32，SDNN 最大绝对误差 11.80043，cluster 为 1.91×10⁻⁶。公开修复待验证。 | [图 30](图解/U06.png) | [Issue](U06/issue.md)（仅 Issue） | [对照](current/base/U06/probe.json) · [复现包](U06/U06-repro.zip) |
| **U08a** 在线 Softmax 分母的布局冲突 | 重放同一份 MLIR，CoreTiling 在 tt.addptr 报布局不一致。改用二维循环状态后，512 个行分母零超差。 | [图 31](图解/U08a.png) | [Issue](U08a/issue.md)（仅 Issue） | [对照](current/base/U08a/probe.json) · [复现包](U08a/U08a-repro.zip) |
| **U29c** SDNN 归一化缺少 rsqrt 链接符号 | 原式无法链接 math_rsqrt，改写 1/sqrt 后仍有 456,251 个输出超差。cluster 原式零超差。 | [图 32](图解/U29c.png) | [Issue](U29c/issue.md)（仅 Issue） | [对照](current/base/U29c/probe.json) · [复现包](U29c/U29c-repro.zip) |

U14 依赖 U13 的核内描述符转换。建议先审 U13，再审叠在其上的 U14 增量。现有 14 份候选均已核对补丁顺序。六份修复在卡 6 的同一构建中合计通过 209/209 项。[U14 增量补丁](U14/after-U13.patch) · [补丁应用顺序](current/coverage/application-order.json) · [组合回执](current/coverage/combined-axis0/build.json)

## 已有讨论与撤回项

U16 可在已开的 [Issue #1111](https://github.com/flagos-ai/FlagTree/issues/1111) 下补充 XPU 接口证据。U09 可在已合并的 [PR #1797](https://github.com/flagos-ai/FlagTree/pull/1797) 下补充完整 grid 的数值复测。N04 在官方打包布局下复验后撤回。以上均不进入新提交数量。[U16 跟帖](U16/comment.md) · [U16 复现](U16/U16-repro.zip) · [U09 跟帖](U09/comment.md) · [U09 输入与重放](U09/U09-repro.zip) · [N04 原 Issue](N04/issue.md) · [N04 原 PR](N04/pr.md) · [N04 打包对照](current/N04-manifest.json)

各编号目录内含相应的复现附件，有 PR 的目录同时提供补丁。五个已提交 PR 均已关联官方 Issue。#1465 与 #1641 的正文原先只有文字或表格，另备两份历史补图供审阅。[本轮复测](本轮复测.md) · [覆盖补全](覆盖补全.md) · [历史提交](历史提交.md) · [扩展审核](扩展审核.md) · [草稿标题](titles.json)
