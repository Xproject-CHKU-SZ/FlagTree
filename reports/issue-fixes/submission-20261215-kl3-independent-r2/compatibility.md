# 补丁基线与应用顺序

本地 FlagTree-official 基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。下表各行按起点独立选择。不同方案有重叠，不要将整个 patches 目录一次性应用。

| 目标 | 使用的补丁或顺序 |
|---|---|
| 已有五项 PR 的存档 | [五项顺序](series/published.series)，依次为 #1465、#1641、#1643、#1646、#1652 |
| 只试另外 14 项 | [从原版开始](series/main14.series)。U13 在 U14 之前 |
| 19 项组合 | [完整顺序](series/combined19.series)。已含 #1643 时使用 F17-after-1643 |
| M175、D05 及 M128 | [按已有改动选择](D05-M175.md) |
| M124 | 原版选 M124.patch，已有 #1643 选 M124-after-1643.patch，已有 19 项选 M124-on-19.patch |
| JIT 与负零 | [先 U33 后 U37](series/sign.series)。已有 19 项改用 [U33 增量再叠加 U37](series/U33-after-19.series) |
| U19 | 已有 #1643 选 U19-after-1643.patch，已有 19 项选 U19-on-19.patch |
| U06 与 U29c | [两步修订](series/sdnn-increments.series) 或 U06-U29c.patch。已有 #1643 选 rows-after-1643.patch，已有 19 项选 rows-on-19.patch |
| M174 与 M194 | [数学和目标链接](series/math-raw.series)。若已有 U05，改用 M174-after-U05.patch |
| 循环与索引 | 原版用 loops.patch，已有 19 项选 loops-on-19.patch |
| BF16、描述符和位运算 | [实测顺序](series/typed.series)。先匹配位码与 SDNN 对象，已有 #1643 时跳过 F24。最后的位运算补丁已含 U37 的常量改动 |
| BF16 填充与掩码统计 | 先补[行布局与事件处理](series/typed-rows.series)，负零再按[完整顺序](series/typed-keys.series)引入 JIT 增量。不要重复加入 U06-U29c 或完整 U33 |
| M128 | 按 [上游差异与增量](overlap.md) 选择。原始 #1720 差异不适用，使用移植版 |
| M197 | [CorrectRows](series/M197.series) 内含新增短行测试，已替换 Short197 |
| M198 设备对照 | [历史实测组合](series/legacy-row-values.series) 才对应 CombinedRows。含 CorrectRows 的[新组合](series/row-values.series) 已构建，离线变换 78/78、生成二进制 12/12，实卡读写 12/12。最小通过顺序为 [M128 → M198](series/dep198-M128.series)，单补丁读写 0/12。见 [四组对照](M198.md) |
| P72 | reference/P72.patch 为历史累计对照，不与独立修订重复叠加 |

## 兼容结果

80 份补丁均有可应用路径，其中 63 份可直接应用在裸基线上，17 份需要前置。能直接应用只表示文本兼容，例如 U14 仍需 U13 的描述符转换。110 条指定路径都从同一官方基线开始，以临时索引逐步执行 git apply --cached --check 和实际应用，启用 --whitespace=error-all，核对最终 Git 树。每条顺序均有同名 series 文件。[逐补丁结果](evidence/patch-audit.csv) · [完整清单](evidence/compatibility.json)

44 份 FlagTree PR 稿含更新和暂缓稿，按先后次序两两组合，跳过相同文件名的已应用前置。1,892 个方向中 1,807 个可以直接追加，8 个已包含，77 个需要适配或拆分。冲突涉及相同文件、已有等效修改或缺失上下文。[逐对顺序、终点树和首个冲突](evidence/pr-pairs.csv)。未列为已验路径的组合不能推断编译或设备结果。不存在将全部补丁顺序遍历一遍的统一提交方案。

- D05 已含 M175 和 #1954 的对应修改。与 M128 及循环补丁共用时，按 [先 D05](series/loops-and-merged-D05.series) 或 [先循环](series/merged-D05-after-loops.series)。
- 独立 U33 包含等价网格缓存修改，避免与 D03 重复。words 已包括负零常量修正，完整验证用 typed-keys。U05 与 M174 同时试用时按 [适配顺序](series/M174-after-U05.series)。
- F24 与独立 sdnn、U19、F17、M124 有交叠。已有 #1643 时使用上表的适配补丁。未列出适配的冲突仍须分开提交。
- legacy 前缀用于保留 19:05 版本短行对照，不能把这些树的测试归给 CorrectRows。[M197 单独修订](patches/M197.patch) 对应最终短行实测树。

- M189 旧补丁只补核心头，冷构建仍缺 GPU 头。已重新核对 [独立版](series/M189.series) 和 [19 项后追加](series/M189-on-19.series)。P72 仍为旧树。
- [U26h](series/U26h.series) 仅调整私有 LM 写入。U26b 是读路径，两个方向的结果以逐对表为准。实验性 F18/F19 diff、旧 M189 失败样本均属于对照材料。
- [逐 PR 验收](pr-patches.md) 的每一行只对应一条顺序。兼容清单中的 verified_variant 是原回执映射，不能用作验收字段。

新增顺序是独立失败后的依赖对照。44 份 PR 的原始声明树与补丁未变，1,892 个方向的配对表仍按原声明树解释，不能推断实卡通过。

## 本地复核

解压后在本包根目录执行下面的命令，将 `FLAGTREE_SRC` 指向本地 FlagTree-official 仓库。脚本使用临时索引和临时对象目录，不改变检出内容。去掉 `--series` 和后面的名字可核对全部组合。

```bash
python3 check_series.py --repo "$FLAGTREE_SRC" --series D05-full merge-after-D05 typed-keys
```

`series/` 中每行是相对于本包根目录的文件。下面的命令只使用新的临时索引，不会改动当前工作树。将 `BUNDLE` 指向解压后的目录，在包含基线对象的仓库执行。

```bash
set -eu
export GIT_INDEX_FILE="$(mktemp -d)/submission.index"
git read-tree c4133920ea8851ec60f756f3c8b2a75425b7c778
while IFS= read -r patch; do
  git apply --cached --check --whitespace=error-all "$BUNDLE/$patch"
  git apply --cached --whitespace=error-all "$BUNDLE/$patch"
done < "$BUNDLE/series/combined19.series"
git write-tree
```

本包共核验 110 种补丁或顺序。上例应生成 `114ddfc6f1f809c0b3eef1327dd5e04014b72186`。所有终点在 [兼容清单](evidence/compatibility.json) 中可查。`verified_variant` 为空时没有旧版本映射。本轮独立验证另见 [逐 PR 清单](evidence/pr-verification.csv)。各主题的实测范围见 [测试清单](results.csv)。已有 PR 编号沿用本地记录，未刷新远端 CI。
