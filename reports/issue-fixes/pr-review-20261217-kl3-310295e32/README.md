# FlagTree 官方 main 加 26 份 PR 的 KL3 整合复测

**本次实机补测 25/25 通过。** [实机报告](integrated/physical.md) · [逐例结果](integrated/physical.csv) · [实测回执](integrated/physical.json)

**历史失败清单中与本批相关的 704 条记录均已按原测试范围复测通过。** 26 份原始草稿有 3 对文本冲突。按本地修订顺序应用后未发现剩余文本冲突，完整回归未发现新的组合故障。#2037 的 4 项低精度补测依赖运行库配置，默认配置仍能复现差异。

[筛选历史记录](history.html) · [筛选历史记录](history.html) · [逐条历史清单](integrated/history.csv) · [逐 PR 汇总](integrated/summary.csv) · [整合补丁](integrated/combined.patch) · [26 份增量](integrated/series/) · [顺序与树哈希](integrated/delivery.json) · [325 对冲突检查](integrated/conflicts.json) · [实测回执](integrated/results.json)

```mermaid
flowchart LR
 A["官方 main 2f003bd86"] --> B["26 份 PR<br/>本地解决 3 对冲突"]
 B --> C["XPU Release<br/>b07735ed2165"]
 C --> D["历史失败 704 条"]
 D --> E["493 条设备测试<br/>211 条主机检查"]
 C --> F["此前待测 110 条"]
 F --> H["101 条设备测试通过"]
 F --> J["补齐 9 条实测<br/>合计 110/110"]
 style J fill:#d8efe9,stroke:#108674,color:#144d43
```

从 [FlagTree 官方 main](https://github.com/flagos-ai/FlagTree/commit/2f003bd868f6b89826aa45f6e5f958c6dded8a3d) 干净导出，在隔离目录加入 26 份 PR 和已记录的本地修订，含 #1997 的 INT32 零填充。官方库的本地 HEAD、origin/main、远端 main 一致。[主线和 26 个 PR 头](integrated/official.json)已在运行前后复核。完整树为 `b07735ed216512353d0409e50ad9eb09f6848770`。#2001 已转正式，不在这批 26 份草稿内。GitHub 分支和草稿均未修改。

首轮完整回归于北京时间 2026-12-18 08:11:26 至 2026-12-18 08:29:18 在共享 P800 KL3 队列上运行。核对了每组输入、实际加载的动态库、位码、SDK、运行前后健康及租约释放。结果只对应整合版。

## 哪些历史失败已经复测

| 来源 | 结果 | 核验方法 |
|---|---:|---|
| 历史失败清单 | 704/704 | 原官方基线 609 条、依赖对照 88 条、此前交付实验 7 条。设备测试 493 条，含补做的长输入 8 条，另有主机检查 211 条 |
| 历史待测清单 | 110/110 有设备实测 | 9 项已补齐，二进制与原离线编译逐一相同 |
| 首轮整合新增失败 | #2044 窗口 6/6、#1997 独立 INT32 2/2、#2037 低精度 4/4 | 保留了旧结果及 [复测映射](integrated/earlier-runs.json)。#2037 的未对齐对照仍为 0/4 |

[记录明细](integrated/history.json)以原表行号、用例名、参数和实际作业回执核验。原测试名重复的探针核对所有对应下标。7 条历史交付失败分别用更大保护区覆盖 3 条缓存写回，用扩展精度夹具覆盖 4 条带行距输入。6 条窗口测试修订了读写次数假设。每项匹配依据均列入明细。历史记录会重复，不能与本轮执行次数相加。

## 完整回归与后续实测

| 范围 | 结果 | 计数说明 |
|---|---:|---|
| 本次实机补测 | 25/25 | 9 项低精度，16 项长输入从预热扩展到数值验证，另列 |
| P800 主计划 | 998/998 | 45 组，含计时、交叉覆盖和 #2042 的 16 项长输入编译预热 |
| 补测 | 73/73 | 11 组，直接运行 3 个交付文件 44/44，扩展数据类型 29/29 |
| 主机 | 277/277 | 10 套 230 项，18 组离线探针 47 项 |
| [构建专项](integrated/build-checks.json) | 2/2 | #1996 复制 3 项和 ABI 4 项，#2019 依赖 6 项、头文件 43 份和对象 10 个 |
| 交付测试覆盖 | 685/685 | 25 个文件的 684 个新增或修改节点和 1 个已有节点，已匹配通过回执 |
| 另行复核 | 42/42、6/6 | #1997 交付版整份文件及两组诊断，存在重复覆盖，单列 |

## #2037 的 4 项低精度结果

教程 FP32 原回归两种仿射均无超差。补测使用未中心化的 16×1024 高偏置输入，种子 61，ε=0.001。相同 P800 和 9 月版 XPyTorch 下，移除 `XMLIR_LAYER_NORM_ALIGN_GPU` 复现 4 项失败。Python 启动前设为 `1` 后 4 项通过。编译结果与 P800 eager FP32 的超差从 14,113/65,536 降至 0。

| 输入 | 仿射 | 未对齐超差 | 对齐后超差 | 对齐后对 eager 最大绝对差 | 对 CPU 最大绝对差 |
|---|---|---:|---:|---:|---:|
| FP16 | 恒等 | 11,225 | 0 | 4.29e-06 | 1.19e-06 |
| BF16 | 恒等 | 476 | 0 | 5.72e-06 | 4.77e-07 |
| FP16 | 随机 | 2,087 | 0 | 6.85e-07 | 1.79e-07 |
| BF16 | 随机 | 325 | 0 | 1.07e-06 | 1.19e-07 |

独立 ATen 进程确认差异来自原生 LayerNorm 的逆标准差。对 CPU FP64，均值一直一致，逆标准差从 52/64 行超差降至 0。候选写回前 FP32 值按 `atol=rtol=0.003` 对照 eager，按 `0.0003` 对照 CPU FP64 公式转 FP32。输入、仿射参数、编译结果及低精度写回哈希保持一致。保护区、逐位舍入均通过，未放宽阈值。

[两次原生对照与每组统计](integrated/layernorm.json) · [原始输入和复现命令](integrated/repro/README.md) · [上轮默认环境记录](integrated/previous-run.json)

## #1997 已补齐独立 INT32 零填充

初版 40 项只覆盖嵌套 INT32。补测独立描述符时，SDNN 的整数填充未在合法化过程中转为有效指令，降到 LLVM 后填充分支只剩跳转。短行读取后再写满一行，会带出尾部旧值。原输入复测和按区域计数均确认这一点。修订 `KL3Storage.cpp`，对掩码读取的 INT32 描述符显式选择填充值，同时给 `test_xpu_coverage.py` 添加两种 SDNN 设置。

| 16 行，源宽 → 目标宽 | 修订前 SDNN 填充错误 | 修订后 | 有效区与保护区 |
|---|---:|---:|---:|
| 109 → 128 | 304 / 304 | 0 | 0 |
| 128 → 103 | 无需填充 | 0 | 0 |
| 1 → 128 | 2,032 / 2,032 | 0 | 0 |

关闭 SDNN 时三组均无差异。两种路径在原补测 2/2 通过。[原始结果与复测](integrated/before-fix.json) · [两文件补丁](integrated/correction.patch) · [填充及保护区记录](integrated/guards.json)

## #2044 和 #2046

| 检查 | 对照与实测 |
|---|---|
| [#2044](2044/body.md) 写回窗口 | 原断言把初始化写入计入输出，旧组合断言又假设读写次数相同。改为核对最后一次读取与首次输出之间的地址和偏移。首轮未修基线 0/6，本次整合版 6/6，另[拒绝 30 个故意破坏的反例](integrated/window-controls.json) |
| #2044 与 #1993 | P800 行距 24/24，原地 Softmax 24/24。FP16、BF16、FP32 均切换标量开关。偏置行距 12、16、29、8192，输出为 FP32。原地宽度 12、16、28、32，低精度用同输入独立重算 FP32 观察值并核对舍入回写。两侧保护区均完好。交付行距文件另有 24 项重复覆盖 |
| [#2046](2046/body.md) 网格缓存 | 首轮离线等值回调复用 0/12 → 12/12，缓存 60 项降至 12 项。P800 网格套件 7/7，25 次同步启动中位 45.08 µs |
| #2046 与 #1998 | 三种精度、四种宽度、静态及回调两种网格，24 种配置各发射 4 次。96 次无结果错误、缓存异常增长或两侧各 1,024 个保护值改写 |

[首轮主机正反对照](integrated/controls.json) · [复现说明](integrated/repro/README.md) · [保护区与缓存](integrated/guards.json)

[本轮 70 项编译和 96 次缓存预热](integrated/supplements.json)均通过。其中 6 项窗口测试与 277 项主机回归重叠。12 组同签名静态和回调网格的缓存计数及二进制均一致。

## 合并方式

325 对原始草稿中有 3 对文本冲突，已经在交付补丁中处理。**线上原分支仍有冲突。** 在官方 `2f003bd868f6b89826aa45f6e5f958c6dded8a3d` 上使用一份 [combined.patch](integrated/combined.patch)，或按 [delivery.json](integrated/delivery.json) 中的 `series` 顺序应用 26 份增量补丁。两条路径得到同一棵树，均通过 `git diff --check`。单个 PR 目录中的 `full.patch` 用于独立审阅，分别在主线验证过干净应用，不能将这 26 份独立补丁直接顺次叠加。`revision.patch` 只记录相对原草稿的本地修改。

| 冲突 | 处理 |
|---|---|
| #1998 与 #2010 | 先应用被 #1998 包含的 #2018。合并 `LoadStoreOpToLLVM.cpp` 的周期掩码、窄块、物理行距、预填、逐列读取和零字节保护 |
| #2035 与 #2042 | 在 `TritonToTritonXPUPass.cpp` 区分 TLE 的 BF16 暂存和普通布局折叠，同时保留 #2040 的列归约约束 |
| #2021 与 #1995 | 保留 FP32 tanh 的饱和与极小值处理，再增补低精度重载、链接及同文件测试 |

## 26 份本地草稿

| PR | 正文和范围 | P800 主计划 | 补测 | 主机 | 代码 |
|---|---|---:|---:|---:|---|
| [#1993](https://github.com/flagos-ai/FlagTree/pull/1993) | [短行向量宽度与 DMA 边界](1993/body.md) | 31/31 | — | 42/42 | [补丁](1993/full.patch) |
| [#1994](https://github.com/flagos-ai/FlagTree/pull/1994) | [私有 LM 掩码写入与同步顺序](1994/body.md) | 94/94 | — | 12/12 | [补丁](1994/full.patch) |
| [#1995](https://github.com/flagos-ai/FlagTree/pull/1995) | [设备库选择与低精度数学重载](1995/body.md) | 11/11 | — | 9/9 | [补丁](1995/full.patch) |
| [#1996](https://github.com/flagos-ai/FlagTree/pull/1996) | [SDNN 预编译对象与 ABI 检查](1996/body.md) | 3/3 | — | 1/1 · 构建已核对 | [补丁](1996/full.patch) |
| [#1997](https://github.com/flagos-ai/FlagTree/pull/1997) | [主机描述符展开与发射参数](1997/body.md) | 40/40 | 2/2 · 42/42 交付版 | 6/6 | [补丁](1997/full.patch) |
| [#1998](https://github.com/flagos-ai/FlagTree/pull/1998) | [窄块写回与周期掩码](1998/body.md) | 89/89 | — | — | [补丁](1998/full.patch) |
| [#2008](https://github.com/flagos-ai/FlagTree/pull/2008) | [超长内核名与 ELF 转换](2008/body.md) | 5/5 | 8/8 | 3/3 | [补丁](2008/full.patch) |
| [#2010](https://github.com/flagos-ai/FlagTree/pull/2010) | [掩码读取复用与物理行距](2010/body.md) | 245/245 | — | 90/90 | [补丁](2010/full.patch) |
| [#2016](https://github.com/flagos-ai/FlagTree/pull/2016) | [标量 erf 精度与负零](2016/body.md) | 3/3 | 2/2 | 1/1 | [补丁](2016/full.patch) |
| [#2017](https://github.com/flagos-ai/FlagTree/pull/2017) | [IR 重试与缓冲预算下限](2017/body.md) | 3/3 | — | 8/8 | [补丁](2017/full.patch) |
| [#2018](https://github.com/flagos-ai/FlagTree/pull/2018) | [多结果归约与空核计数](2018/body.md) | 60/60 | 18/18 | 6/6 | [补丁](2018/full.patch) |
| [#2019](https://github.com/flagos-ai/FlagTree/pull/2019) | [并行冷构建的 TableGen 依赖](2019/body.md) | 3/3 | — | — · 构建已核对 | [补丁](2019/full.patch) |
| [#2020](https://github.com/flagos-ai/FlagTree/pull/2020) | [短行逐点核分工](2020/body.md) | 25/25 | — | 25/25 | [补丁](2020/full.patch) |
| [#2021](https://github.com/flagos-ai/FlagTree/pull/2021) | [FP32 tanh 饱和与极小输入](2021/body.md) | 5/5 | 1/1 | 1/1 | [补丁](2021/full.patch) |
| [#2033](https://github.com/flagos-ai/FlagTree/pull/2033) | [循环归约后的写回索引](2033/body.md) | 3/3 | — | 1/1 | [补丁](2033/full.patch) |
| [#2034](https://github.com/flagos-ai/FlagTree/pull/2034) | [SM86 兼容目标解析](2034/body.md) | 5/5 | 4/4 | 2/2 | [补丁](2034/full.patch) |
| [#2035](https://github.com/flagos-ai/FlagTree/pull/2035) | [核内描述符与 BF16 暂存](2035/body.md) | 11/11 | — | 16/16 | [补丁](2035/full.patch) |
| [#2036](https://github.com/flagos-ai/FlagTree/pull/2036) | [连续 FP32 激活双缓冲](2036/body.md) | 44/44 | 6/6 | 5/5 | [补丁](2036/full.patch) |
| [#2037](https://github.com/flagos-ai/FlagTree/pull/2037) | [LayerNorm 教程的均值误差](2037/body.md) | 1/1 | 4/4 | 1/1 | [补丁](2037/full.patch) |
| [#2038](https://github.com/flagos-ai/FlagTree/pull/2038) | [FP32 exp2 溢出与性能](2038/body.md) | 3/3 | 2/2 | 1/1 | [补丁](2038/full.patch) |
| [#2039](https://github.com/flagos-ai/FlagTree/pull/2039) | [短 DMA 后的描述符填充](2039/body.md) | 30/30 | — | 2/2 | [补丁](2039/full.patch) |
| [#2040](https://github.com/flagos-ai/FlagTree/pull/2040) | [普通与 TLE 逐列归约](2040/body.md) | 138/138 | — | 8/8 | [补丁](2040/full.patch) |
| [#2041](https://github.com/flagos-ai/FlagTree/pull/2041) | [流水缓冲区地址空间](2041/body.md) | 13/13 | — | 6/6 | [补丁](2041/full.patch) |
| [#2042](https://github.com/flagos-ai/FlagTree/pull/2042) | [布局分配与循环状态切片](2042/body.md) | 53/53 | — | 24/24 | [补丁](2042/full.patch) |
| [#2044](https://github.com/flagos-ai/FlagTree/pull/2044) | [Softmax 物理行距与写回窗口](2044/body.md) | 48/48 | 24/24 | 6/6 | [补丁](2044/full.patch) |
| [#2046](https://github.com/flagos-ai/FlagTree/pull/2046) | [按实际网格维度复用 JIT 缓存](2046/body.md) | 32/32 | 2/2 | 1/1 | [补丁](2046/full.patch) |

## 环境与边界

- Python 3.10，PyTorch 2.9.0+cu129，`FLAGTREE_BACKEND=xpu`。使用隔离的 XPyTorch `XMLIR--973b654ed-dev+2026091814`、XHPC 70600918，启动前设置 `XMLIR_LAYER_NORM_ALIGN_GPU=1`。没有改变共享安装。旧 3 月库不支持本次配置，其他宽度和直接 SDK 路径仍须单独验证。[部署文件校验](integrated/runtime.json)
- 替换两版设备位码交替运行 20 轮，标量 erf 中位数从 323.26 到 279.37 µs，SiLU 从 15552.53 到 798.01 µs。连续 FP32 sigmoid 为 84.23 µs，eager 为 73.63 µs。[原始计时样本](integrated/timing.json)只代表所测配置。
- [上轮离线编译](integrated/extended-compile.json)的 9 项已完成[实测](integrated/physical.md)。未证明全部历史 NoC 超时已解决。#1962 原帖的编译问题、整模和 A100 任务得分、其他后端均不在本轮结论内。
- [早期验证](tested.json)、[首轮补丁](integrated/as-built.patch)、[补零前的构建对照](integrated/equivalence.json)及各 PR 的历史附件保留原始版本。以本轮 [交付清单](integrated/delivery.json) 和 [结果](integrated/results.json) 为准。
