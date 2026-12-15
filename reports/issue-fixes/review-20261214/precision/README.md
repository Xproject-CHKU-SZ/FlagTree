# FlagTree 官方基线、五项 PR 和跨精度复测
<!-- 39-start -->

> **2026 年 12 月 15 日补测**　[39 项结果及新问题](39项逐项复测.md)　[逐项 CSV](39项逐项复测.csv)　[完整索引与精度](index.html)  
> [P72 官方基线累计修订](patches/official-p72.patch)　[版本与文件哈希](patches/p72n71.json)　[F06 v19 至 v24](patches/f06-v19-to-v24.patch)　[FP16 残差 v25](patches/f06-v24-to-v25.patch)　[评分塔](patches/scoring-tower-39.patch)  
> 新版仍待设备及完整任务核验。下方 P69、N69 等版本的实卡结果沿用原记录。
<!-- 39-end -->

> **[P69 / N69 历史实卡结果](续验.md)　·　[相对官方 6380a8882 的累计补丁](patches/official-p69.patch)　·　[P69 / N69 清单](patches/p69n69.json)**  
> P69 和 N69 的历史设备回归为 345/345 和 348/348，另各通过 199 项专项。原始归约和二分查找已在大分块上复测。[修订及验收结论](续验.md)　[v19 累计差分](patches/f06-v19-from-v11.patch)

2026 年 12 月 14 日，北京时间　·　[逐项审核](index.html)　·　[可筛选 CSV](coverage.csv)　·　[完整记录](coverage.json)　·　[补丁校验单](patches/manifest.json)　·　[独立 wheel](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/f06_p800-0.3.90+v51e.audit20261214.v11-py3-none-any.whl)

![设备续验](续验.png)

**建议保留在本地审核。** P69 和 N69 在 P800 通过行归一化、跨核同步和尾块统计的原反例。前期工作区套件中的 M164、独立 SDNN 三结果归约、完整任务精度及性能分列。未改 GitHub 分支、审批、Issue 正文和 749 冻结任务。

## 怎样读这份审核

- [2026-12-14 13:56 的 GitHub 快照](../审核.html)记录五个 XPU workflow 均等待维护者批准超过 30 天，作业数为零。CLA 和标签检查成功。五对 Issue 与 PR 当时都开放，#1465、#1643 还有合并冲突。[检查记录](../Actions.csv)与[原始快照](../evidence/github/snapshot.json)保留。此处未宣称远端已通过或已提交新版本。
- 扫描 [342 条索引](../../index.json)。专项 209 条，复核归档 52 条，非算术 81 条。241 个编号的 676 个精度栏带逐项依据，含失败、主机对照、离线编译和历史回执。原 39 条均已补充局部证据。详见[逐项核查](39项逐项复测.md)及[全量验收表](全量验收核查.csv)。
- [历史原回执](../../../../work/2026-12-14/github-pr-review/fix/precision/historical-56.json)覆盖 56 份双版本材料，其中 71 个历史测试名在首次主机回归中匹配到 28 个通过、39 个跳过、4 个未匹配。审核页中 84 个原路径仅展示路径文字，含已迁移、目录、工作区外或不适合网页直接打开的文件。归档包只随附本次核心证据。审阅历史链接应使用原工作区。
- 每个精度格标明原始实参、计算、写回或接口的适用范围。Int、Bool、复数、Float8、NVFP4 与驱动限制另列。缺 SDK 入口不能据此判断硬件不支持。未按本次诊断扣减整模失败数，未将公开输出相同折算为任务达标。

## 版本链与反例

| 版本 | 官方基线及增量 | 工作区快照 | 证据 |
|---|---|---|---|
| 首轮 | 原生 [c85deb785](https://github.com/flagos-ai/FlagTree/commit/c85deb785b2b99c656c77767390b72cd5871b875)，逐份移植后组合 143/143 | feaf3f969 加原有改动 141/143，SiLU 错值及取模拒绝预期不同 | [单项与组合](../retest/复测.md) |
| 五项修订 | G · 41c8100c454c，246/246 | H · 21412545753c，249/249 | [专项](../fixes/README.md)与[回执核对](../../../../work/2026-12-14/github-pr-review/fix/checked-slot0gh.json) |
| 追加 U13、U14、F17、U39、U44 | P · 714e8e00bc6a，345/345 | N · f312fdd7fe4f，346/348，两个 M164 用例编译失败 | [官方](../../../../work/2026-12-14/github-pr-review/fix/runs/combined0/fixedP/suite/receipt.json)与[工作区](../../../../work/2026-12-14/github-pr-review/fix/runs/combined0/fixedN/suite/receipt.json) |
| 独立 v11 | P 与 N 各 235 个主机测试及 10 个子检查，周期 513/2048 × 两种范围各 4 次离线成码 | v11 对 P 的 83 文件主机回归为 1,461 通过、437 个子检查通过、57 跳过、2 个警告 | [离线成码](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/stage-final2.json)与[主机报告](../../../../work/2026-12-14/github-pr-review/fix/precision/host-complete7/host.json) |

不同版本的总数和同一套测试中的编译子项不累加。设备使用 P800 KL3。主机使用厂商 Torch 2.9.0+cu129 与 Triton 3.6.0，关闭加速器可见性。独立 CPU 数值对照为 Torch 2.9.1+cpu，Triton 3.5.1 环境对未调用的 TLE 装饰器做导入适配。官方原始目录仍为干净的 c85deb785，组合代码在隔离目录构建。

| 原 Issue 与 PR | 根因、修订与验证 | 仍需留意 |
|---|---|---|
| F21 [#1458](https://github.com/flagos-ai/FlagTree/issues/1458) / [#1465](https://github.com/flagos-ai/FlagTree/pull/1465) | 线性地址化丢失一维取模周期。保留读周期和真实写掩码。周期 7 无读掩码、写 19 个，10 个错读降到 0，哨兵未改。 | M164 属于 F06 插入阶段，旧结果仍单列。 |
| F22 [#1640](https://github.com/flagos-ai/FlagTree/issues/1640) / [#1641](https://github.com/flagos-ai/FlagTree/pull/1641) | 广播折叠只核形状，元素类型不同会断言。两版各自对原始和缩减 IR 均 2/2 通过。 | 验证的是 IR 合法性。 |
| F24 [#1642](https://github.com/flagos-ai/FlagTree/issues/1642) / [#1643](https://github.com/flagos-ai/FlagTree/pull/1643) | BF16 经过寄存器和 SDNN 写回时丢失最近偶数舍入。两组 512 点仿射的 128、108 项偏差均降到 0。U43 去除对函数名子串的误判，曾经 12 项未写回，现 12/12。 | 早期合并 U13 时曾漏掉 F24 的写回修改，已舍弃中间版本，最终 P 重放补丁按文件核对。 |
| N01 [#1645](https://github.com/flagos-ai/FlagTree/issues/1645) / [#1646](https://github.com/flagos-ai/FlagTree/pull/1646) | 指数分组在降层后被逐通道拆拼。用真实 ELF 核查两次纯指数分别为 0/32、0/1024 个提取/指数指令。Add + Softmax 的提取数 242→2。 | 仍有 384 条标量指数。图回放中位数 G 114.53 对 eager 77.19 µs，H 109.01 对 77.07 µs。 |
| U07 [#1651](https://github.com/flagos-ai/FlagTree/issues/1651) / [#1652](https://github.com/flagos-ai/FlagTree/pull/1652) | 原始缺 tt.silu，乘 −1 产生的表达式又漏匹配 tt.sigmoid。修订保留激活语义与表的完整范围键。SiLU ±40 超差 52,222→0，9 组各 65,536 点最大绝对差不超过 1.967×10⁻⁵。 | 单算子、QuickGELU 识别、GEMM 尾处理和半精度写回各自验收。 |

[五项分开审阅的补丁与性能数据](../fixes/README.md)含自动调优和缓存测试。两版各 9 项、8 个子检查和 7 项缓存检查通过，另有 17 项未选中。历史草稿描述修订前状态，不能直接作为最新发布文字。

## 编译器联测与根因

**F17 与 M164**　exp2 的表生成没有沿用 exp_range。修正后，单算子及 GEMM 尾处理的显式 −10:5 窗口中，正区间超差 1,537→0，两版各 16 项、18,948,096 个 FP32 输出，最大相对差 0.000134818。另各 8 组由 FP16 或 BF16 读入、显式升 FP32 并写回 FP32。窗口表达式变化暴露 F06 依赖文本拼写定位阶段的问题。现按实际阶段及后续分支插入，识别合法范围后缀并保留完整查表键。两库共 8 次生成的表摘要相同。首次 v11 检查脚本沿用旧版 142 文件断言，在执行测试前失败，修正为读取清单 147 文件后全部重跑。[首次回执](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/stage-final.json)和[复测回执](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/stage-final2.json)同时保留。

**U13、U14**　原始 mixed-output.ttir（7ff32526fcc1）第 64 行曾因存储值和指针类型不同被拒绝。保留混合描述符和真实写回宽度。两库按原 8×1×1 网格发射，四种比例各 65,536 个 BF16 输出及前后保护区通过。对相同实参 P800 eager FP32 舍入到 BF16 逐位一致。对 CPU FP64 舍入的逐位差为 0、0、2,287、20,959，其中后两组纯零符号分别 2,022 和 20,620，其余 265、339 个极小值的最大幅度差为 2.847×10⁻³⁸。CPU 参考与设备参考不能混称逐位一致。[逐值分解](../../../../work/2026-12-14/github-pr-review/fix/precision/u14-bits1.json)　[官方原例编译](../../../../work/2026-12-14/github-pr-review/fix/precision/replay-final/fixedP/mixed-output.json)

**U39、U44**　取负丢负零、BF16↔Int16 位重解释被按 32 位算术处理。修复后每库在 cluster 和 SDNN 实发 24 组，4,194,148 个有效位模式与符号位异或参考完全一致，包含 NaN 载荷。纯位操作的结论不覆盖任意算术混用。[实卡复核](../../../../work/2026-12-14/github-pr-review/fix/precision/measured-b.json)

**U09**　[#1797](https://github.com/flagos-ai/FlagTree/pull/1797) 原补丁不应被归为组合回退。20 项包原网格 3/3，叠加 M31、M103、M119、M140、M141 后 0/3。P 和 N 各重放三份原 TTIR 通过 make_ttxir，后续修复覆盖了循环、分支与重编译，P18 六份二进制已与历史全网格通过件匹配。[重放例](../../../../work/2026-12-14/github-pr-review/fix/precision/replay-final/fixedN/generic0.json)

## Sigmoid 从源图到发射

**前期 P 和 N 的分块对照**　P 和 N 分别对 61 组 cluster 图离线编译，各 50 组生成 vsigmoidf，11 组仍用标量除法。后者均是块长 512 或 1,024 的 FP16，包含有、无周期偏置。块长 1,024 在 64 核上每核只有 16 个值，不能组成 512 位的 32 路 FP16 向量。块长 2,048 时两路输入各一次向量转换，进入 16 路 FP32 的 vsigmoidf。大块内联后仍有逐通道 exp 和 div。F18、F19 的独立 sigmoid 与直接倒数写法在同一库三种精度、三种分块下 9/9 二进制相同。显式张量 1 且交换加数的版本匹配情况相同，二进制只在 1/9 相同。没有据此改变通用分块默认值。

[核对结果](../../../../work/2026-12-14/github-pr-review/fix/precision/forms1/checked.json)　[122 份程序摘要](../../../../work/2026-12-14/github-pr-review/fix/precision/forms1/forms.json)　[FP16 块 1,024](../../../../work/2026-12-14/github-pr-review/fix/precision/forms1/fixedP/fp16-1024-2-768.mlir)　[FP16 块 2,048](../../../../work/2026-12-14/github-pr-review/fix/precision/forms1/fixedP/fp16-2048-2-768.mlir)

| 层级 | 可复核观察 | 对优化决策的影响 |
|---|---|---|
| F06 识别 M03、M163 | 具名参数、ATen、方法与交换次序统一。真实 QuickGELU 识别 35/76→76/76，另一组 FX 路径 41/78→78/78。 | 保留别名、额外消费者和副作用。识别成功不证明目标指令已向量化。 |
| U19 指令 | 两套库各 28 份离线产物。FP16 周期 768、131,059 个值、块 32,768 的 QuickGELU 读入两次扩展、一次窄化和一次公开写回。可见 vsigmoidf，内联后仍有 128 条 exp、128 条 div、22 个 mfence。块 1,024 的 exp 和 div 各 2 条。 | 原因包括向量函数内部的标量计算和本地存储同步。静态计数随分块和展开变化，不能直接当成时间比。 |
| CoreTiling 与 LoopGrid | 既有 FP32 连续整块每核 256/512，双缓冲预取一块。原型中每核 512 的 LM 实现双缓冲 58.156 µs，三缓冲 58.745 µs。4,194,304 个值，五轮含 JIT 91.212→65.486 µs，同轮 eager 60.146 µs。 | 保留已有验证范围的默认优化。未将这些设置套用到低精度、重叠、尾块和手动缓冲。 |
| U33 发射与缓存 | 旧版关键字调用走通用入口，热核查询 12/12 命中，重编译 0 次。位置参数仍做张量特化，手工 flat 绑定与常规调用不同。保持同一设备二进制，复用句柄 58.384 对 eager 57.851 µs，普通入口 63.528 对 58.414 µs。 | 额外开销来自参数特化、两级查询、流及设备查询、钩子和包装。现有默认快路径两机各改善 1.619、1.810 µs，普通热调用仍慢。 |

[产物摘要](../../../../work/2026-12-14/github-pr-review/fix/precision/code-checked.json)　[向量 IR](../../../../work/2026-12-14/github-pr-review/fix/precision/code-a/fixedG/fp16-fp16-0-32768-2-768/pr.make_llir.repro.mlir)　[设备库内联后 LLVM](../../../../work/2026-12-14/github-pr-review/fix/precision/code-a/fixedG/fp16-fp16-0-32768-2-768/target.ll)　[目标汇编](../../../../work/2026-12-14/github-pr-review/fix/precision/code-a/fixedG/fp16-fp16-0-32768-2-768/target.s)　[分块流水实测](../../review-20261212/U19-tune.html)　[JIT 实测](../../review-20261212/U19-JIT.html)　[发射覆盖](../../review-20261212/U33-default.html)

## 入口、候选和低精度边界

- **M58、M60、M65、M161**　旧分段入口遗漏 5 种组合，引擎候选可能在覆盖未完整时被提前去重。隔离副本统一整图、分段和评分塔的签名。v11 中 12 个策略 × 3 个入口，11 个备选能分别胜出，错误的次要输出被拒绝。中位数与均值选择分歧时再测。测试使用编译和计时替身。旧实卡诊断中 CLIP-L 284.840→204.269→196.088 ms，8 个公开输出相对原路径逐位相同，MPNet 146.524→97.713 ms。不能将旧诊断作为 v11 的设备速度或任务得分。[派发回执](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/dispatch.json)　[旧诊断说明](../../../../work/2026-12-14/f06-retest-749-sept-align/fp16-diagnosis/why-missed.md)
- **M158、M159**　按真实掩码乘法、两个同轴求和和夹紧顺序匹配，保留原 dtype。126 个主机正例各 5 个值逐位正确，6 个反例不改图，6 个私有副本检查通过。P800 v2 输入为低精度，Int64 掩码转 FP32。输出商、分子、分母、乘积均为 FP32。FP16 六种形状的 24 项逐位相同，BF16 在 13×384、18×384 的 8 项相同，之后进程退出 124。当时当时当时当时当时剩余四形状和独立 FP32 设备对照未完成。后续记录见[最新复测](续验.md)。后续记录见[最新复测](续验.md)。后续记录见[最新复测](续验.md)。后续记录见[最新复测](续验.md)。后续记录见[最新复测](续验.md)。[已完成结果](../../../../work/2026-12-14/github-pr-review/fix/runs/combined0/fixedN/pairfp16/pair.json)　[部分结果](../../../../work/2026-12-14/github-pr-review/fix/runs/combined0/fixedN/pairbf16/pair.json)　[超时记录](../../../../work/2026-12-14/github-pr-review/fix/runs/combined0/fixedN/pairbf16/receipt.json)
- **M165、M166、N09**　没有可见设备时不查序号，存在设备的错误继续抛出。恢复可选点积、拆分、归约和评分接口，常规搜索不自动加入未经 P800 验证的旧评分核。保留 Torch 2.9 的 boxed 返回、追踪监听和缓存元数据。早期 7 项失败源自测试夹具漏传，补齐原夹具后重跑。
- **M167、M67**　源码环境跳过了独立包的一项入口测试。安装 v8 后的四个失败包括 CPU 误用 CUDA 同步、路由记录为空和编译选项漏传。v9 将 CPU 校验切换过宽，5 个舍入用例失败，其中 3 项错值。v11 保留低精度 FP32 参考和中间显式舍入，CPU 计时跳过 CUDA 同步，正常传递 mode 与 options。没有验证器、容差或策略时只编译原生路线，显式策略或验证仍交给原选择器。[v8](../../../../work/2026-12-14/github-pr-review/fix/precision/host-complete4/host.json)　[v9](../../../../work/2026-12-14/github-pr-review/fix/precision/host-complete5/host.json)　[v11](../../../../work/2026-12-14/github-pr-review/fix/precision/host-complete7/host.json)　[三种类型与四输出](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/entry.json)

### 五个历史算子的独立 CPU 复算

每项取原尺寸，三种同类型和两种混合类型各 6 次，合计 150 次，23,623,680 个输出。所有输入按实际精度取值后对照 CPU FP32 与 FP64。旧输出均未被覆盖，仿射用例另有参数更新。以下为对同操作数 CPU FP32 的最大绝对差。FP16 与 BF16 的两列均取最后窄化之前的实际值。

| 问题 | FP32 | FP16 前值 | BF16 前值 | FP16 输入配 FP32 偏置 | BF16 输入配 FP32 偏置 |
|---|---:|---:|---:|---:|---:|
| F03 | 0 | 0 | 0 | 0 | 0 |
| F11 | 1.4305e-06 | 9.5367e-07 | 9.5367e-07 | 9.5367e-07 | 9.5367e-07 |
| F25 | 2.3842e-07 | 2.3842e-07 | 2.3842e-07 | 2.3842e-07 | 2.3842e-07 |
| F43 | 4.7684e-07 | 4.7684e-07 | 4.7684e-07 | 4.7684e-07 | 4.7684e-07 |
| N12 | 3.7253e-09 | 3.7253e-09 | 3.7253e-09 | 3.7253e-09 | 3.7253e-09 |

FP32 写回按绝对与相对容差均 0.0003、FP16 前值均 0.003 复核，均无超差。BF16 未借用 FP16 阈值。在 10 份实际生成的 C++ 内核的原有写回旁另存前值，60 次公开写回哈希均与未插桩及观测值重舍入一致。部分同低精度 eager 运算在加法后已经舍入，结果与融合路径有差异。保留同类型逐位差和上游输入误差，不能以 CPU 结果替代 P800。

[按组核对](../../../../work/2026-12-14/github-pr-review/fix/precision/cohort.json)　[原始输出与参考](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/operator1.json)　[写回前值](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/precast1.json)　[原 C++](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/precast/F11/torch.float16/original.cpp)　[观测 C++](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/precast/F11/torch.float16/observed.cpp)

## 前期版本的审核与复放

1. 复现前期 P 可将干净的 c85deb785 与 [当时完整补丁](patches/official-complete.patch) 核对。若已使用 [五项组合补丁](../fixes/patches/combined.patch)，只追加 [后续增量](patches/official-followup.patch)。也能在五项组合上依次使用 [U13、U14](patches/U13-U14.patch) 与 [F17、U39、U44](patches/F17-U39-U44.patch)。三种应用路径核验同一 Git 树 68928fa240f864413360a00c6fbe492e249cdaca，共 41 个文件。
2. 本地 F06 依赖原工作区，独立按 [manifest](patches/manifest.json) 中 f06.series 的 12 个补丁顺序审核，43 个文件逐一核对。包含测试和分段入口副本。F06-runner.patch 仅供对照，当前 749 的两个入口脚本和 wheel 与冻结哈希相同。官方组合未包含整套 F06、历史 25 项包或全部历史性能补丁。
3. [wheel 清单](../../../../work/2026-12-14/github-pr-review/fix/precision/v11/build.json)的 SHA-256 为 71924d7e484ff983ae3888a77df0bb11fdd6e48b17d7c48e049d7ade3d92bed0。仅在独立目录验证。未替换现用任务环境，未推送分支。原生日常库、官方库、补丁库和 CPU 脚本分别保留证据。
4. 前期 37 次调度前检查均无可用空卡，四台机器后续复查也无可分配卡。未改禁用名单，未恢复旧队列。此后 v11 的原周期用例在两库各通过 177 项。后续设备结果见[最新复测](续验.md)。正式整模按同批 A100 的 score_flag_gems_off 分别核 FP32 与 FP16，未生成新的正式分数。

v11 已独立准备 [12 组复测清单](../../../../work/2026-12-14/github-pr-review/fix/precision/job-audit11-1.json)，预检通过。当时的检查[仍未获可用设备](../../../../work/2026-12-14/github-pr-review/fix/audit11-1.log.zst)，没有后台预订。此前[四机复查](../../../../work/2026-12-14/github-pr-review/fix/free-b5.log.zst)和[旧版的 37 次检查](../../../../work/2026-12-14/github-pr-review/fix/checkv8.log.zst)保留。压缩日志可从项目根以 `python3 scripts/log_archive.py cat 原始路径.log` 读取。

[原始 GitHub 与本地核对](../README.md)　·　[原版工件和旧草稿](../更新草稿.md)　·　[关联清单](../议题清单.csv)
