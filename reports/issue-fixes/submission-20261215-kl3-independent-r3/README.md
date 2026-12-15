# FlagTree 官方独立验证 · R3

2026-12-15　[审阅页](index.html) · [九份结果](dependencies.md) · [逐 PR 判定](pr-patches.md) · [验证矩阵](evidence/pr-verification.csv) · [补丁清单](pr-patches.csv) · [分项结果](results.csv) · [筛选表](screening.csv)

44 份 FlagTree PR 中 **44 份通过，0 份待复核**。本轮从 R2 的 9 份中补齐 9 份。M159 Issue 单列。仅本地验收，未查询 GitHub，未对外提交。

~~~mermaid
flowchart LR
 A[R2 通过 35] --> D[R3 通过 44]
 B[R2 待复核 9] --> C[补齐 9]
 C --> D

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

## 复核范围

- 官方基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。XPU Release、CPython 3.10、LLVM 22、XTDK 19。补丁共 83 片，149 种顺序，1,892 个有向配对。静态兼容只证明可应用。
- 测试机 3、物理卡 6、P800 KL3。检查显存、占用、打开设备的进程与协调器租约，预留后复查。验收记录包含矩阵乘、加一、回读和同步，前后校验和均为 2080。U26h 的一次辅助诊断超时，保留现场并排除。详见 [实卡清单](evidence/dependencies/runs.csv)。
- 通过项中 3 份按主机或编译验收，其余包含设备记录。[主机与编译记录](evidence/dependencies/host-results.csv)与卡上结果分列。R3 共享测试不累计，组合通过仅适用于列明的顺序和树。无整模精度或性能结论。
- 113 份稿件含新 Issue 59、新 PR 39、更新 12、待复核 Issue 1 和厂商稿 2。XDNN 单列。

[本轮变更](changes.md) · [稿件哈希](draft-audit.csv) · [补丁兼容](compatibility.md) · [M198 最小前置](M198.md) · [MiniLM](MiniLM.md) · [13 项补证](remaining.md) · [原始证据](evidence/README.md) · [索引同步](evidence/index-sync.json) · [统计](evidence/verification.json)

## 离线核验

将 BUNDLE 设为解压目录，在项目根执行。

~~~bash
python3 -B "$BUNDLE/check_evidence.py"
python3 -B "$BUNDLE/check_series.py" --repo ../FlagTree-official
~~~

[包内校验](SHA256SUMS) · [补丁顺序校验](evidence/series-check.txt) · [离线审阅页检查](evidence/ui-check.txt)。本包保留本地证据路径，供内部审阅。R2 及更早版本未更新。工作目录中的同名 build3.py 入口按已有构建回执重建，未确认与旧脚本逐字节一致。验收依照留存的源码树、补丁、实际加载库与测试输入指纹。
