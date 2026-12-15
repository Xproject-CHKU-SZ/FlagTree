# 补丁基线与应用顺序

本地 FlagTree-official 基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。下表各行按起点独立选择。不同方案有重叠，不要将整个 patches 目录一次性应用。

| 目标 | 使用的补丁或顺序 |
|---|---|
| 已有五项 PR | [五项顺序](series/published.series)，依次为 #1465、#1641、#1643、#1646、#1652 |
| 只试另外 14 项 | [从原版开始](series/main14.series)。U13 在 U14 之前 |
| 19 项组合 | [完整顺序](series/combined19.series)。已含 #1643 时使用 F17-after-1643 |
| M175、D05 及 M128 | [按已有改动选择](D05-M175.md) |
| M124 | 原版选 M124.patch，已有 #1643 选 M124-after-1643.patch，已有 19 项选 M124-on-19.patch |
| JIT 与负零 | [先 U33 后 U37](series/sign.series)。已有 19 项改用 U33-on-19，再叠加 U37 |
| U19 | 已有 #1643 选 U19-after-1643.patch，已有 19 项选 U19-on-19.patch |
| U06 与 U29c | [两步修订](series/sdnn-increments.series) 或 U06-U29c.patch。已有 #1643 选 rows-after-1643.patch，已有 19 项选 rows-on-19.patch |
| M174 与 M194 | [数学和目标链接](series/math-raw.series)。若已有 U05，改用 M174-after-U05.patch |
| 循环与索引 | 原版用 loops.patch，已有 19 项选 loops-on-19.patch |
| BF16、描述符和位运算 | [实测顺序](series/typed.series)。先匹配位码与 SDNN 对象，已有 #1643 时跳过 F24。最后的位运算补丁已含 U37 的常量改动 |
| BF16 填充与掩码统计 | 先补[行布局与事件处理](series/typed-rows.series)，负零再按[完整顺序](series/typed-keys.series)引入 JIT 增量。不要重复加入 U06-U29c 或完整 U33 |
| M197 与 M198 设备值 | [合用顺序](series/row-values.series)。此对照保留循环修订前的 D05 版本，只用于重现设备检查。短行数值仍失败 |
| P72 | reference/P72.patch 是累计对照，含多个 PR 的内容，仅供复测 |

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

本包共核验 95 种补丁或顺序。上例应生成 `114ddfc6f1f809c0b3eef1327dd5e04014b72186`。所有终点在 [兼容清单](evidence/compatibility.json) 中可查。`verified_variant` 为空时仅确认补丁可应用和 Git 树一致，不声明独立编译或设备通过。各主题的实测范围见 [测试清单](results.csv)。已有 PR 编号沿用本地记录，未刷新远端 CI。
