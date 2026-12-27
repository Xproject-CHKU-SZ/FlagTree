# FlagTree M204 / M205 / M210 / M212 / M230 官方库复现包

北京时间 2026-12-27。官方基线取本地纯净仓库 `/run/media/f/f/FlagTree-official` 的 `main`，并已执行 `git pull --ff-only`。

```mermaid
flowchart LR
 A["flagtree-official git pull<br/>4cb78fda4 / tree 15953dadee"] --> B["Git tree 导出 + XPU Release 构建<br/>libtriton.so 25603efb9550"]
 B --> C["M204 填充行写回"]
 B --> D["M205 混合归约"]
 B --> E["M210 并发 SDNN 降低"]
 B --> F["M212 尾块位置扫描"]
 B --> G["M230 矩阵行分桶"]
 C --> C1["官方：719 / reason[7]<br/>修复：rc=0 bad=0"]
 D --> D1["官方：719 / reason[26]<br/>修复：rc=0 bad=0"]
 E --> E1["官方：3/64 一致，16/16 竞态<br/>修复：64/64，0 竞态"]
 F --> F1["官方：490/4128 错<br/>修复：rc=0 bad=0"]
 G --> G1["官方原核：rc=0 bad=0<br/>属 F06 生成器防护，非官方库缺陷"]
```

## 结论

| 编号 | 官方纯净库 | 候选修复 | 处置 |
| --- | --- | --- | --- |
| M204 | **已复现**：P800 发射官方 AOT 镜像后返回 719，驱动记录 `reason[7] dma operation length equal zero` | `rc=0`，`bad=0`，最大误差 0，保护区与输入未改写 | 已备 issue、PR、补丁和复现包 |
| M205 | **已复现**：P800 返回 719，驱动记录 `reason[26] sm rdwr conflict` | `rc=0`，`bad=0`，最大误差 0，保护区与输入未改写 | 已备 issue、PR、补丁和复现包 |
| M210 | **已复现**：16 个真实 SDNN IR 四线程重放，只有 3/64 镜像与串行一致，16/16 出现竞态 | 64/64 与串行镜像一致，0 竞态 | 已备 issue、PR、补丁和复现包 |
| M212 | **已复现**：P800 位置扫描 4,128 个输出中 490 个错误，最大绝对差 2 | `rc=0`，`bad=0`，最大误差 0 | 已备 issue、PR、修订补丁和复现包 |
| M230 | **未作为官方库缺陷复现**：官方编译的原始掩码矩阵核在 P800 输出正确，`rc=0 bad=0` | 生成器早退可把进入核体的程序数由 108 降至 54 | 缺陷位于本地 F06 生成器；不造官方 issue/PR |

## 官方纯净库身份

- 本地 Git：`/run/media/f/f/FlagTree-official`，`origin=https://github.com/flagos-ai/FlagTree.git`。
- `git pull --ff-only` 将 `main` 从 `42d851774` 快进到 `4cb78fda4d9131e81de8b862cfce5ea56647b3aa`（2026-12-26 15:10:04 +0800）。
- 提交树为 `15953dadeef260370b18431cf28c22b0b79aae58`。所有已跟踪文件无修改；目录中原有 19 个未跟踪文件，未进入 Git tree 导出，也未参与构建。
- 已构建的 `official/main` 与上述提交树逐项一致，`source-manifest.json` 校验 8,467 个文件。构建为 `Release xpu LLVM22 XTDK19 CPython3.10`。
- 官方库 `libtriton.so` SHA-256：`25603efb9550e89b797da8d8614d1a4f6b650deff3d1698b81debe194c26e5cc`；设备位码 `27987cdc846912f16fcbdd1000ed372c482c267d7f890ed3d40d16f853bd34ae`；`third_party/xpu/backend/compiler.py` SHA-256：`cab688a727b5ba235acd1c0b180a9048b0e2b43e3e49d9b2ab76d83c90915a9a`。
- 上卡环境：项目协调器租约下的第 1 主机物理 6 号卡，`/dev/xpu5`，PCI `0000:b6:00.0`，容器镜像摘要 `sha256:be0376e89e5bb7e6ad83b8964d99e0c1c3de810f23f317be64d951f17baa92db`。每项上卡前后均独立自检并核对保护区。两项官方故障均按流程退卡、重新准入并完成原生自检。

完整的机器可读记录见 [results.json](results.json)、[results.csv](results.csv)、[official-baseline.json](official-baseline.json)。

## 四个 PR 联合应用复验

2026-12-27 03:02 完成。把 M204、M205、M210、M212 四个补丁同时应用到同一官方 `4cb78fda4` 源码树，无冲突；联合库 `libtriton.so` 为 `826765d9d9a4…`，源码树 `b8e6069d78f4…`。

- M210：联合库主机并发回归 16/16 模块串行成功，四线程 `64/64` 与串行一致，0 竞态；2 个锁边界测试通过。
- 编译：联合库生成 108 个目标 AOT 核全部成功，包括 M204 10 个变体、M205 2 个变体和 M212 96 个宽度×分块组合。M212 宽度为运行时参数，每个分块只产生一个唯一二进制。
- P800 扩展实测：15/15 通过，全部 `rc=0 bad=0 max_abs=0`，保护区与输入不变、前后原生自检通过。包括 M204 7 项（FP32/FP16、宽度 77/122/195、cut0/cut7、`buffer_size_limit=1024`）、M205 2 项、M212 六种分块各一项。
- 联合库对最初四个缩减核以及 M204/M205/M212 全部受影响变体生成的镜像，与对应单补丁库逐字节一致。

详细表、镜像哈希和原始回执见 [联合复验报告](validation/pr-all/README.md)。这是算子/编译器层复验，未重跑完整模型得分。

## 目录

- `issues/M204-issue.md`、`M205-issue.md`、`M210-issue.md`、`M212-issue.md`：可按既有中文格式提交的 Issue 正文。
- `prs/M204-pr.md`、`M205-pr.md`、`M210-pr.md`、`M212-pr.md`：对应 PR 正文；官方编号尚未创建，统一写“待补官方编号”。
- `patches/M204.patch`、`M205.patch`、`M210.patch`、`M212.patch`：均以官方 `4cb78fda4` 为基线。M212 是经过本次缩减核验证的修订候选；旧本地草稿未直接沿用。
- `repro/M204-repro.zip`、`M205-repro.zip`、`M210-repro.zip`、`M212-repro.zip`：各自独立的复现包，包含测试源码、候选补丁、官方/修复 AOT 镜像或 16 份 SDNN IR，以及原始回执摘录。
- `evidence/`：上卡关键回执按编号展开，便于不打开嵌套 zip 直接核对。
- `m230/M230-官方库复核.md`：M230 的负向复核依据。

## 判定口径

“已复现”指官方纯净源码构建的编译器生成内核或执行并发降低时，在目标 P800 上直接出现与本地 M 编号原始根因一致的故障码、错误类型或数值差异。修复侧使用同一官方提交叠加单个补丁后重建的库生成 AOT 内核，输入、参考值、发射网格、保护区与运行器相同。没有把候选算子通过外推到整模得分，也没有把 M230 的运行器侧空块保护计入官方库修复。
