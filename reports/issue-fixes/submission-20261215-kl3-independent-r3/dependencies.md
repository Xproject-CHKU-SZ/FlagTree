# 九份 PR 的依赖验收

官方基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。本轮新增 9 份通过，0 份待复核。每个树号链接到对应的证据汇总。

~~~mermaid
flowchart LR
 M128 --> M198
 M174 --> R[raw tanh 3/3]
 M194 --> R
 F24 --> sdnn
 sdnn --> M188
 sdnn --> rounding
 U33 --> U37 --> rounding
 F24 --> U38 --> words
 J[JIT 适配增量] --> words
 L[U26e 对齐增量] --> H[U26h 含 U26i]
~~~

| PR | 结论 | 应用顺序 | 验收树或待复核树 | 组合结果 |
|---|---|---|---|---|
| [M174](prs/M174-pr.md) | 通过 | [M194 → M174](series/math-reverse.series) | [`7e8238eb2826`](evidence/dependencies/claims/M174/receipt.json) | M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 |
| [M194](prs/M194-pr.md) | 通过 | [M174 → M194](series/math-raw.series) | [`7e8238eb2826`](evidence/dependencies/claims/M194/receipt.json) | M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 |
| [M198](prs/M198-pr.md) | 通过 | [M128 → M198](series/dep198-M128.series) | [`69b1ca5590bc`](evidence/dependencies/claims/M198/receipt.json) | 两片变换 78/78、二进制 12/12、实卡读写 12/12。最终四片读写同为 12/12。 |
| [U38](prs/U38-pr.md) | 通过 | [F24 → U38-after-rounding](series/short-U38.series) | [`a04cba8716a9`](evidence/dependencies/claims/U38/receipt.json) | 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 |
| [sdnn](prs/sdnn-pr.md) | 通过 | [F24 → rows-after-1643](series/rows-after-1643.series) | [`58197745e7fd`](evidence/dependencies/claims/sdnn/receipt.json) | 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 |
| [M188](prs/M188-pr.md) | 通过 | [U06-U29c → M188](series/r3-obj2.series) | [`92e9ddd8d5e4`](evidence/dependencies/claims/M188/receipt.json) | 两片与指定三片 0065cddfc93f 各自复制 3/3、ABI 正反例 4/4、整数 84/84。 |
| [words](prs/words-pr.md) | 通过 | [F24 → U38-after-rounding → words-after-U38 → jit-after-typed](series/short-words-jit.series) | [`bd35dd6fb9c3`](evidence/dependencies/claims/words/receipt.json) | 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 |
| [rounding](prs/rounding-pr.md) | 通过 | [F24 → rows-after-1643 → rounding-after-1643 → U33 → U37](series/r3-full.series) | [`7f0466a64bce`](evidence/dependencies/claims/rounding/receipt.json) | 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 |
| [U26h](prs/U26h-pr.md) | 通过 | [U26e-lm64 → U26h → U26h-ordered-select → U26h-sync-lm](series/r3-sync.series) | [`4b16e17dab15`](evidence/dependencies/claims/U26h/receipt.json) | 编译 12/12。实卡原用例 12/12、行诊断 20/20、尾部边界 24/24。另有连续换输入 8/8 组，每组 20 次。输入与保护区均正确。 |

## 两条 rounding 路径

下表每行均从 F24 起步。行修订负责同步，U33 区分 JIT 缓存键，U37 保留常量构造时的负零。未测项用横线表示。反转谓词和行保护属于编译检查。

| 组合与回执 | 树 | 掩码统计 | 填充 | 常量 | 谓词 | 行保护 |
|---|---|---:|---:|---:|---:|---:|
| [仅追加 rounding](evidence/closeout/r2-gaps/rounding-device/receipt.json) | baf389d67628 | 18/54 | 0/12 | — | 42/42 | [3/3](evidence/pr-verification/rounding/suite3/cases.xml) |
| [rows-after-1643 → rounding-after-1643](evidence/dependencies/r3rows-round/receipt.json) | 2733ccde8b5c | 54/54 | 0/12 | — | 42/42 | 3/3 |
| [rounding-after-1643 → U37](evidence/dependencies/r3rr-both/receipt.json) | b633975cb693 | — | 3/12 | 0/12 | — | — |
| [rounding-after-1643 → U33](evidence/dependencies/r3jonly-both/receipt.json) | 9ce2044809a6 | — | 0/12 | 2/12 | — | — |
| [rounding-after-1643 → U33 → U37](evidence/dependencies/r3sign-roundsign/receipt.json) | 8e29a9f0131a | 18/54 | 12/12 | 12/12 | — | — |
| [rows-after-1643 → rounding-after-1643 → U33 → U37](evidence/dependencies/r3full-union/receipt.json) | 7f0466a64bce | 54/54 | 12/12 | 12/12 | 42/42 | 3/3 |

2733ccde8b5c 行统计 54/54、填充 0/12、谓词及行保护 45/45。8e29a9f0131a 填充与常量各 12/12、统计 18/54。两支单独均未全过。先走负零分支再加行片，或把 rounding 放到最后，都到达本轮实测的 7f0466a64bce。

## U26h 分路诊断

[R2 完整回执](evidence/closeout/main/U26h-device/receipt.json) 中，宽 128 为 4/4。宽 256 和 512 在 FP16、BF16 下的 select 与 store 都不通过，最大误差 1181 至 2316。仅遗漏尾部 5 列最多影响 5 × 23 = 115。

[现场快照](evidence/dependencies/incident/snapshot.zip) 保留了 12 个已返回观测。8 元素直接写回 4/4、普通指针索引加掩码行和 4/4。整块 LM 复制后逐点写回，宽 256 的两种类型在每行 0、32、…、224 列保留输出哨兵，宽 512 两种类型逐点正确。12 条观测输入及两端保护区完好。后续探针 440 秒超时，驱动记录 `_probe` 的 task timeout。缺后检，整轮不纳入验收。该现象不能单独定位到 DMA。原进程已退出，本轮未重放该二维写回探针。

[观测](evidence/dependencies/incident/observation.json) · [中止记录](evidence/dependencies/incident/STOP.json) · [驱动现场](evidence/dependencies/incident/prior-incident.json) · [重新取得租约的原生自检](evidence/dependencies/r3sdnn-bfrows/native.json)

移除对齐、选择顺序或同步后原套件分别为 4/12、10/12、11/12。完整 U26e 代替对齐片时树为 47d65e3faa2e，独立通过 56/56。原 U26h 单片仍不通过。早期超时探针未计入验收。

## U26h 与 U26i 的消融对照

原 U26h 在全 1、未做尾掩码的行归约中分别得到 1696 和 1952，应为 256 和 512。每行多出的 1440 等于 240 × (7 − 1)，与整块复制后仍含旧哨兵 7 一致。输入和两端保护区均保持不变。对齐后此项恢复。BF16 的按列选择和同步复制仍各需一项改动。

| 配置与实卡回执 | 树 | 分项通过 | 观察 |
|---|---|---|---|
| [原片行诊断](evidence/dependencies/U26h-rowtrace/receipt.json) | 740b0334acb7 | 4/20 | 只有全 7 用例通过，保护区 20/20 |
| [U26c + 原片](evidence/dependencies/r3copy-tile/receipt.json) | 4b85ca3226a9 | 4/12 | 未补齐宽 256 和 512 |
| [F24 + 原片](evidence/dependencies/r3fonly-tile/receipt.json) | b7a80f79ea47 | 4/12 | 未补齐宽 256 和 512 |
| [原片 + 选择顺序](evidence/dependencies/r3sel-tile/receipt.json) | cd7675b054a0 | 4/12 | 缺对齐和同步 |
| [U26e + 原片](evidence/dependencies/r3tle-tile/receipt.json) | 8dbba3063db8 | 10/12 | 剩 BF16 select 两项 |
| [仅取 U26e 对齐 + 原片](evidence/dependencies/r3align-tile/receipt.json) | c07ea1af9330 | 10/12 | 与完整 U26e 的 12 份二进制一致 |
| [对齐后行诊断](evidence/dependencies/r3align-rowtrace/receipt.json) | c07ea1af9330 | 20/20 | 全 1、哨兵、计数、行标签和完整输入 |
| [最小树去同步](evidence/dependencies/r3fixed-verified/receipt.json) | db2738676629 | 52/56 | BF16 宽 512 仍读到旧值 |
| [完整 U26e 树去同步](evidence/dependencies/r3ordered-verified/receipt.json) | e654306d5ed2 | 52/56 | 同样缺少复制前同步 |
| [最小树去选择顺序](evidence/dependencies/r3nomask-tile/receipt.json) | 2bf794d9808b | 10/12 | BF16 两档宽度仍错位 |
| [最小树去对齐](evidence/dependencies/r3nopad-tile/receipt.json) | d97a0f35aa92 | 4/12 | 两种精度、两档宽度均失败 |
| [最小修订树](evidence/dependencies/r3sync-verified/receipt.json) | 4b16e17dab15 | 56/56 | 原始 12、行诊断 20、额外边界 24 |
| [最小树热缓存](evidence/dependencies/r3sync-stability/receipt.json) | 4b16e17dab15 | 8/8 | 每组 20 次更换输入，保护区各 32 个元素 |
| [完整 U26e 树](evidence/dependencies/r3syncall-verified/receipt.json) | 47d65e3faa2e | 56/56 | 独立验证，不重复计数 |

U26b 与原 U26h 合用时，[12 份二进制](evidence/dependencies/isolation/r3load/binaries.json) 与[原片](evidence/dependencies/isolation/standalone.json)逐一相同，未重复上卡，也不将其列为通过的前置。U26c 和 F24 均无实卡改善。仅抽取[64 字节对齐](patches/U26e-lm64.patch)后，再应用 [U26h](patches/U26h.patch)、[选择顺序](patches/U26h-ordered-select.patch)、[私有 LM 写屏障](patches/U26h-sync-lm.patch)。完整 U26e 和对齐增量互斥。两条修订树的 12 份二进制[逐一相符](evidence/dependencies/isolation/tile-fingerprints.json)，均有独立实卡回执。性能未测。

## 分组归因与原件

### M174

可单独应用，raw 需配套 M194。 M194 单用能链接，数值 0/3。 补齐数学重载和 tanh 实现。单用离线 6/6、常规 tanh 8/8，raw 0/3 停在链接。 M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。

MathRaw 原合片与两份当前补丁按文件拆出的 6 段差异逐字节相同。测试脚本、raw 源与用例名一致。共享一份组合回执，未重跑。已有 U05 时另用 M174-after-U05.patch，该适配树不沿用此结果。

[MathRaw-raw](evidence/dependencies/MathRaw-raw/receipt.json) · [Math16-tanh](evidence/dependencies/Math16-tanh/receipt.json) · [M174-device](evidence/closeout/main/M174-device/receipt.json) · [Raw194-raw](evidence/dependencies/Raw194-raw/receipt.json) · [proof.json](evidence/dependencies/proof.json) · [tree.json](evidence/dependencies/MathRaw-raw/tree.json) · [M174](evidence/pr-verification/M174/receipt.json)

### M194

可单独应用，raw 需配套 M174。 M174 常规 tanh 8/8，单用 raw 0/3，LLVM 19 读入 LLVM 22 的 xpu3s 位码失败。 按当前目标筛选链接库，单用三种精度均执行，数值 0/3。 M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。

MathRaw 原合片与两份当前补丁按文件拆出的 6 段差异逐字节相同。测试脚本、raw 源与用例名一致。共享一份组合回执，未重跑。

[MathRaw-raw](evidence/dependencies/MathRaw-raw/receipt.json) · [Math16-tanh](evidence/dependencies/Math16-tanh/receipt.json) · [M174-device](evidence/closeout/main/M174-device/receipt.json) · [Raw194-raw](evidence/dependencies/Raw194-raw/receipt.json) · [proof.json](evidence/dependencies/proof.json) · [tree.json](evidence/dependencies/MathRaw-raw/tree.json) · [M194](evidence/pr-verification/M194/receipt.json)

### M198

先合入 M128。 仅 M128 变换 20/78、读写 3/12。 M198 区分掩码和回填，单片变换 78/78、二进制 12/12、读写 0/12。 两片变换 78/78、二进制 12/12、实卡读写 12/12。最终四片读写同为 12/12。

M197 → M198 → D05-full → M128-after-D05 是另一棵树 bc433705d343。三种精度与四种模式相同，四片只作交叉对照。

[dep198-M128-values](evidence/closeout/next/dep198-M128-values/receipt.json) · [M128-minus198](evidence/closeout/r2-controls/M128-minus198/receipt.json) · [M198-values](evidence/closeout/198/M198-values/receipt.json) · [row-values-values](evidence/closeout/198/row-values-values/receipt.json) · [extra.json](evidence/remaining/dep198-M128/cse1/extra.json) · [cases.xml](evidence/remaining/dep198-M128/suite2/cases.xml) · [M198](evidence/pr-verification/M198/receipt.json)

### U38

只需 F24。 F24 的 BF16 等设备专项 57/57，提供 CMake 上下文。 U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。

文件名保留原适配片名称。追加 rounding 后与原声明顺序同树 bccdd5a0b0d4。旧树 40/40 未重复计入。

[r3u38-coverage](evidence/dependencies/r3u38-coverage/receipt.json) · [U38-device](evidence/closeout/next/U38-device/receipt.json) · [order.json](evidence/dependencies/order.json) · [U38](evidence/pr-verification/U38/receipt.json)

### sdnn

完整行契约需 F24。 F24 负责 BF16 舍入及共享加载，设备专项 57/57。 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。

复用同树同库的行契约、事件和仿射回执。U06 最大绝对误差 1.91e−6，U29c 三种路径最多 2.39e−6。原仿射文件内 cluster 空核 3/18 单列，属于 M175 的多结果归约范围，不计为本 PR 通过。

[r3sdnn-bfrows](evidence/dependencies/r3sdnn-bfrows/receipt.json) · [Rows24-affine](evidence/dependencies/Rows24-affine/receipt.json) · [r3sdnn-U06](evidence/dependencies/r3sdnn-U06/receipt.json) · [r3sdnn-U29c](evidence/dependencies/r3sdnn-U29c/receipt.json) · [r3sdnn-integer](evidence/dependencies/r3sdnn-integer/receipt.json) · [RowFix-rowcontract](evidence/dependencies/RowFix-rowcontract/receipt.json) · [Rows24-rowcontract](evidence/dependencies/Rows24-rowcontract/receipt.json) · [Rows24-events](evidence/dependencies/Rows24-events/receipt.json) · [sdnn](evidence/pr-verification/sdnn/receipt.json)

### M188

最短为独立行片 U06-U29c，已有 F24 则用 rows-after-1643。 独立行片已有整数 84/84，负责将 INT64 拆为两个 32 位字。 M188 修复对象复制并检查 ABI。单片主机 7/7，三类 INT64 离线探针失败。 两片与指定三片 0065cddfc93f 各自复制 3/3、ABI 正反例 4/4、整数 84/84。

已有 F24 时按 F24 → rows-after-1643 → M188，整数覆盖普通 60、按行 12、混合 12。两条路径树不同，回执分列。整数结果证明兼容性，不能把 84 项的通过归因于对象复制。

[r3obj2-integer](evidence/dependencies/r3obj2-integer/receipt.json) · [sdnn-integer](evidence/closeout/r2-gaps/sdnn-integer/receipt.json) · [r3sdnn-integer](evidence/dependencies/r3sdnn-integer/receipt.json) · [r3obj-integer](evidence/dependencies/r3obj-integer/receipt.json) · [abi.json](evidence/dependencies/builds/r3obj2/abi.json) · [abi.json](evidence/dependencies/builds/r3obj/abi.json) · [M188](evidence/pr-verification/M188/receipt.json)

### words

F24 → U38-after-rounding，正负零另需 jit-after-typed。 U38 短序列 40/40。加 words 后正负零 0/12。 words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。

jit-after-typed 的 5 段文件差异与 U33 对应文件逐字节一致，省去与 U38 冲突的 driver.py。实卡 jit.py 为 91d2a98f2ab4043c1a7cb7d6474d9d8ac16c8ca7e33dbd835da92f85c79600cb。勿再叠加完整 U33 或 U37。

[r3signed-wordall](evidence/dependencies/r3signed-wordall/receipt.json) · [r3words-constant](evidence/dependencies/r3words-constant/receipt.json) · [r3u38-coverage](evidence/dependencies/r3u38-coverage/receipt.json) · [proof.json](evidence/dependencies/proof.json) · [order.json](evidence/dependencies/order.json) · [words](evidence/pr-verification/words/receipt.json)

### rounding

F24，统计需 rows-after-1643，负零需 U33 与 U37。 行契约 24/24、事件 12/12。U33 → U37 常量 12/12。 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。

2733ccde8b5c 行统计 54/54、填充 0/12、谓词及行保护 45/45。8e29a9f0131a 填充与常量各 12/12、统计 18/54。两支单独均未全过。先走负零分支再加行片，或把 rounding 放到最后，都到达本轮实测的 7f0466a64bce。

[r3full-union](evidence/dependencies/r3full-union/receipt.json) · [rounding-device](evidence/closeout/r2-gaps/rounding-device/receipt.json) · [r3rows-round](evidence/dependencies/r3rows-round/receipt.json) · [r3jonly-both](evidence/dependencies/r3jonly-both/receipt.json) · [r3rr-both](evidence/dependencies/r3rr-both/receipt.json) · [r3sign-roundsign](evidence/dependencies/r3sign-roundsign/receipt.json) · [proof.json](evidence/dependencies/proof.json) · [rounding](evidence/pr-verification/rounding/receipt.json)

### U26h

先取 U26e 的 LM 64 字节对齐，已有完整 U26e 则跳过对齐片。 基线 select 编译 6/6、掩码写 0/6。完整 U26e 已过按轴归约 138/138。对齐增量配原 U26h 实卡 10/12。 U26h 转换写谓词并逐元素保护，单片编译 12/12、实卡 4/12。R3 增补 U26i，保持按列选择的 BF16 通道顺序，同步复制前排空私有 LM 写入。 编译 12/12。实卡原用例 12/12、行诊断 20/20、尾部边界 24/24。另有连续换输入 8/8 组，每组 20 次。输入与保护区均正确。

移除对齐、选择顺序或同步后原套件分别为 4/12、10/12、11/12。完整 U26e 代替对齐片时树为 47d65e3faa2e，独立通过 56/56。原 U26h 单片仍不通过。早期超时探针未计入验收。

[r3sync-verified](evidence/dependencies/r3sync-verified/receipt.json) · [r3sync-stability](evidence/dependencies/r3sync-stability/receipt.json) · [U26h-device](evidence/closeout/main/U26h-device/receipt.json) · [U26h-rowtrace](evidence/dependencies/U26h-rowtrace/receipt.json) · [r3copy-tile](evidence/dependencies/r3copy-tile/receipt.json) · [r3fonly-tile](evidence/dependencies/r3fonly-tile/receipt.json) · [r3tle-tile](evidence/dependencies/r3tle-tile/receipt.json) · [r3align-tile](evidence/dependencies/r3align-tile/receipt.json) · [r3align-rowtrace](evidence/dependencies/r3align-rowtrace/receipt.json) · [r3sel-tile](evidence/dependencies/r3sel-tile/receipt.json) · [r3fixed-verified](evidence/dependencies/r3fixed-verified/receipt.json) · [r3ordered-verified](evidence/dependencies/r3ordered-verified/receipt.json) · [r3syncall-verified](evidence/dependencies/r3syncall-verified/receipt.json) · [r3nopad-tile](evidence/dependencies/r3nopad-tile/receipt.json) · [r3nomask-tile](evidence/dependencies/r3nomask-tile/receipt.json) · [cases.xml](evidence/dependencies/isolation/r3sync/cases.xml) · [cases.xml](evidence/dependencies/isolation/r3syncall/cases.xml) · [tile-fingerprints.json](evidence/dependencies/isolation/tile-fingerprints.json) · [observation.json](evidence/dependencies/incident/observation.json) · [STOP.json](evidence/dependencies/incident/STOP.json) · [U26h](evidence/pr-verification/U26h/receipt.json)

## 计数与适用范围

M174 与 M194 共用一次 raw。整数、零符号、填充和行统计只比较同输入结果，跨树不累加。完整组合和短序列仅在终点完全相同时互证。R2 的单片失败、独立测试和其他组合保留在原始回执中。计数不含整模精度或性能结论。

[作业清单](evidence/dependencies/jobs.json) · [本轮实卡](evidence/dependencies/runs.csv) · [主机与编译](evidence/dependencies/host-results.csv) · [原始日志](evidence/dependencies/logs.zip) · [补丁与缓存凭据](evidence/dependencies/proof.json)
