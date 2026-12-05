# FlagTree 官方 issue 与 PR 提交清单

2026 年 12 月 4 日核对官方 main、公开工单和本地 P800 记录。共准备 **14 份新 issue 正文、14 个单提交 PR 分支、2 份已有讨论的跟帖**。前两项优先考虑 D03 和 U05，两者的补丁都含设备回归测试。所有材料均在本地。 [官方 main 核对提交](https://github.com/flagos-ai/FlagTree/commit/aebed78849f43eb428303472125a956dd118e404) · [贡献说明](https://github.com/flagos-ai/FlagTree/blob/aebed78849f43eb428303472125a956dd118e404/CONTRIBUTING.md) · [PR 标题模板](https://github.com/flagos-ai/FlagTree/blob/aebed78849f43eb428303472125a956dd118e404/.github/PULL_REQUEST_TEMPLATE.md)

```mermaid
flowchart LR
    A["11 月 29 日的 15 项"] --> B["13 项有新 issue 和配套 PR"]
    A --> C["U19 单独报性能问题"]
    A --> D["U16 补充到 #1111"]
    E["11 月 19 日清单另外 3 项"] --> F["F17 向 #1248 提 PR"]
    E --> G["U09 向 #1797 提供回归输入"]
    E --> H["F20 已由 #1709 合并"]
```

## 提交队列

标题和正文分开放置，便于粘贴到 GitHub。每个补丁和对应的 bundle 分支具有相同的 diff。新 issue 正文内嵌可运行的复现文件，每项 ZIP 另含复现及证据。正式提交时可在对应 PR 正文中补一行 `Refs #实际编号`。

| 编号与问题 | issue 标题及正文 | PR 标题及正文 | P800 记录与范围 | 材料 |
|---|---|---|---|---|
| **D03** 等价 callable grid 重复编译 | [\[XPU JIT\] Equivalent callable grids create new specializations on every warmup](D03/issue.md) | [\[BACKEND\] Cache XPU callable grids by their resolved dimensions](D03/pr.md) | 缓存项从 5 降至 1，含实际发射与闭包回收回归 | [复现](D03/D03-repro.zip) · [补丁](D03/changes.patch) |
| **U05** KL3 标量 tanh 饱和区返回 NaN | [\[KL3 libdevice\] FP32 scalar tanh returns NaN for saturating inputs](U05/issue.md) | [\[BACKEND\] Saturate scalar FP32 tanh on KL3](U05/pr.md) | 4 路中 1 路通过变为 4 路通过；负零和极小值另有遗留 | [复现](U05/U05-repro.zip) · [补丁](U05/changes.patch) |
| **N04** XPU wheel 遗漏 SDK 的 llvm-link | [\[Packaging\]\[XPU\] Missing LLVM 19 llvm-link prevents tle.raw payloads from linking](N04/issue.md) | [\[BUILD\] Include the XPU SDK LLVM 19 linker in the wheel](N04/pr.md) | 同一可执行文件使 8 个 raw payload 用例通过；完整 wheel 待测 | [复现](N04/N04-repro.zip) · [补丁](N04/changes.patch) |
| **F17** FP32 exp2 被算成自然指数 | [沿用 #1248](https://github.com/flagos-ai/FlagTree/issues/1248) | [\[BACKEND\] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path](F17/pr.md) | 已有 #1248；本候选覆盖数值问题，其他 XPU 代际未实测 | [复现](F17/F17-repro.zip) · [补丁](F17/changes.patch) |
| **U12** 显式 SM86 目标传给 KL3 LLVM | [\[XPU\] An explicit SM86 CUDA facade target selects an unsupported xpu86 LLVM triple](U12/issue.md) | [\[BACKEND\] Resolve the SM86 compatibility target on an active KL3 XPU](U12/pr.md) | 原生与兼容目标均算得 561，另有无卡构造对照 | [复现](U12/U12-repro.zip) · [补丁](U12/changes.patch) |
| **U13** 核内 BF16 描述符无法转换 | [\[XPU lowering\] In-kernel tensor descriptors cannot lower for a pitched BF16 DMA copy](U13/issue.md) | [\[BACKEND\] Lower in-kernel tensor descriptors for XPU TLE DMA](U13/pr.md) | 15×128 复制区及外侧哨兵逐位正确 | [复现](U13/U13-repro.zip) · [补丁](U13/changes.patch) |
| **U27a** 三阶段流水的 GEP 使用错误地址空间 | [\[KL3 pipeline\] Three stages produce the wrong pointer address space for a 32-byte tile per core](U27a/issue.md) | [\[BACKEND\] Preserve the XPU pipeline buffer address space in GEP lowering](U27a/pr.md) | 32/64 字节 × 1/2/3 阶段的 6 组结果正确 | [复现](U27a/U27a-repro.zip) · [补丁](U27a/changes.patch) |
| **M09** 长入口名导致 ELF 转换或缓存写入失败 | [\[XPU\] Long kernel entry names overflow ELF conversion and assembly-cache basenames](M09/issue.md) | [\[BACKEND\] Bound XPU kernel entry names before ELF conversion](M09/pr.md) | 12、228、287 字符三例各 128 个输出正确 | [复现](M09/M09-repro.zip) · [补丁](M09/changes.patch) |
| **U20** LayerNorm 教程前向的高偏置误差 | [\[Tutorial\] FP32 LayerNorm forward loses accuracy for high-offset inputs](U20/issue.md) | [\[LANGUAGE\] Center FP32 rows in the LayerNorm forward tutorial](U20/pr.md) | 单位仿射参数下，超过容差的输出从 191/524288 降至 0 | [复现](U20/U20-repro.zip) · [补丁](U20/changes.patch) |
| **U26e** 8×128 非末轴归约数值错误 | [\[KL3 reduction\] Non-last-axis reduction returns local slot sums on an 8×128 tile](U26e/issue.md) | [\[BACKEND\] Align XPU TLE local allocations for KL3 vector loads](U26e/pr.md) · 局部修复 | 64 字节对齐恢复全部 8 行的末轴结果；轴 0 仍错 128/128 列 | [复现](U26e/U26e-repro.zip) · [补丁](U26e/changes.patch) |
| **U14** BF16 全局写回的类型转换失败 | [\[XPU TLE\] BF16 global store loses its element type during dtype promotion](U14/issue.md) | [\[DOC\] Describe descriptor writeback for XPU BF16 local computations](U14/pr.md) · 绕行文档 | DMA 写回可用；原 store 的编译器故障保留 | [复现](U14/U14-repro.zip) · [补丁](U14/changes.patch) |
| **U26b** 归约中 masked LM load 的布局不一致 | [\[XPU CoreTiling\] Masked local loads lose operand-layout consistency in a reduction](U26b/issue.md) | [\[DOC\] Correct the cause of masked local-load failures in the XPU reduction guide](U26b/pr.md) · 绕行文档 | 四组形状和类型对照；PR 勘误布局失败的原因 | [复现](U26b/U26b-repro.zip) · [补丁](U26b/changes.patch) |
| **U26c** 短 DMA 后重用的 LM tile 留有旧值 | [\[XPU DMA\] Zero-padded descriptor leaves stale local elements after a short copy](U26c/issue.md) | [\[DOC\] Clarify zero-fill guarantees for short XPU DMA copies](U26c/pr.md) · 绕行文档 | 64×1063 上，首行和由 6140 恢复为 3185 | [复现](U26c/U26c-repro.zip) · [补丁](U26c/changes.patch) |
| **U24** FP32 SiLU 走公开 exp2 的开销 | [\[KL3 performance\] Public FP32 libdevice.exp2 selects an expensive SiLU path](U24/issue.md) | [\[DOC\] Use the built-in exponential for FP32 SiLU on KL3](U24/pr.md) · 绕行文档 | 同一 P800 上约 15.58 对 0.15 ms；限这组输入 | [复现](U24/U24-repro.zip) · [补丁](U24/changes.patch) |
| **U19** 独立 FP32 sigmoid 在 P800 慢于 eager | [\[KL3 performance\] FP32 vector sigmoid is slower than Torch eager on 4M elements](U19/issue.md) | 仅 issue | 419 万个元素，中位数 107.80 对 69.62 µs，数值一致 | [复现](U19/U19-repro.zip) |

## 已有工单与旧材料的处理

- **U16，补充到 [issue #1111](https://github.com/flagos-ai/FlagTree/issues/1111)。** 该讨论已区分 Tsingmicro 与 Ascend 的接口。跟帖补充 XPU 专用命名空间的导出及实测；请求维护者明确各后端的支持范围。[跟帖正文](U16/comment.md) · [复现附件](U16/U16-repro.zip)
- **U09，跟进 [PR #1797](https://github.com/flagos-ai/FlagTree/pull/1797)。** 开放分支已增加 `reshapeConstYieldOperandsToMatchResults` 并处理 then/else 两侧。设备记录来自历史本地补丁，#1797 的头提交仍待运行这 3 份原始 TTIR 和 3 个镜像对照。跟帖附独立回归输入。[跟帖正文](U09/comment.md) · [复现附件](U09/U09-repro.zip) · [所核对的实现](https://github.com/flagos-ai/FlagTree/blob/eb0f20c6d442870f791ab066d59765445084bc32/third_party/xpu/lib/Dialect/TritonXPU/Transforms/Legalize.cpp#L1672)
- **F20，移出新提交队列。** #1709 于 11 月 24 日合并。当前 main 的 `make_ttxir` 仅将匹配内存池容量诊断的异常转为 `OutOfResources`，其他异常原样抛出。[已合并 PR #1709](https://github.com/flagos-ai/FlagTree/pull/1709) · [当前代码](https://github.com/flagos-ai/FlagTree/blob/aebed78849f43eb428303472125a956dd118e404/third_party/xpu/backend/compiler.py#L579)
- **已提交的五对仍开放。** 下表列出可直接跟进的官方记录。

| 编号 | Issue | PR |
|---|---|---|
| F21 | [#1458](https://github.com/flagos-ai/FlagTree/issues/1458) | [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) |
| F22 | [#1640](https://github.com/flagos-ai/FlagTree/issues/1640) | [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) |
| F24 | [#1642](https://github.com/flagos-ai/FlagTree/issues/1642) | [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) |
| U07 | [#1651](https://github.com/flagos-ai/FlagTree/issues/1651) | [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) |
| N01 | [#1645](https://github.com/flagos-ai/FlagTree/issues/1645) | [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) |

旧版 101 项审阅还包括 U06 的 SDNN 多行 LayerNorm、U08a 的在线归约布局和 U29c 的 rsqrt 链接。旧稿附调用方绕行与局部验证，后续审计仍列有后端候选和验证缺口。它们保留在历史清单。本批选用专门针对官方仓库整理的 11 月 29 日 15 项，以及 11 月 19 日审阅中与其不重合的 3 项。FlagGems D06 和厂商 SDK 工单各有独立归属。

## 取用独立 PR 分支

在含上述官方 main 提交的干净 FlagTree 检出中，可逐条导入已准备的分支。以下命令导入 D03。将 PACKET 指向本清单所在目录，其他条目的完整分支名见验证清单。[Git 分支包](flagtree-pr-branches.bundle) · [分支名、提交号、补丁哈希与检查结果](verification.json)

```bash
PACKET=/absolute/path/to/submission-20261204
git bundle verify "$PACKET/flagtree-pr-branches.bundle"
git fetch "$PACKET/flagtree-pr-branches.bundle" refs/heads/codex/p800-callable-grid
git switch -c codex/p800-callable-grid FETCH_HEAD
git show --stat HEAD
```

14 个分支各含一个提交，直接父提交均为 `aebed78849f43eb428303472125a956dd118e404`。本地拟稿提交沿用当前 fork 已发布 P800 修复分支的 `f-zhaoweiming` GitHub noreply 作者身份。也可以在自己的分支上用 `git apply --index "$PACKET/D03/changes.patch"` 使用同一改动。提交目标为 `flagos-ai/FlagTree:main`，各分支可独立审阅。

## 核对范围

- **源码与发布状态。** 官方 main 的远程 ref 和干净检出的 HEAD 均为 `aebed7884`。沿用 11 月 29 日截至 #1801 的官方公开记录核对，再检查 #1802–#1868 的全部 67 条新增记录（10 个 issue、57 个 PR）、已知工单当前状态及 #1797 的代码。查重以公开标题、正文、相关讨论和具体代码为依据。[官方 issue](https://github.com/flagos-ai/FlagTree/issues) · [官方 PR](https://github.com/flagos-ai/FlagTree/pulls)
- **补丁。** 逐项核对旧包 SHA-256，在独立 Git 索引里从同一 main 应用 14 个补丁，检查差异格式，再由 bundle 导入全套分支并比对每个 diff。各补丁涉及的文件与各自实测基线相比均无上游内容差异。F20 的过期补丁不适用当前 main，其上游处置已单列。
- **本次主机验证。** N04 复跑 4 组临时 SDK 打包组合；U20 从本次基线及补丁版分别提取教程前向函数，SHA-256 与对应的 P800 运行记录相同。
- **硬件结果。** 15 项主档的 P800 对照来自 11 月 29 日的 `92f8c7574`；F17 的修复前后对照和 U09 的本地候选对照来自 `e6a8799cc`。12 月 4 日未在当前 main 重新构建设备后端或复跑 P800，也未运行官方 CI。所列数值属于各自的算子、编译、打包或教程实验。

