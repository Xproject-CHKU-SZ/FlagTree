# FlagTree-official 实测与提交清单

[官方 main c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778) · [筛选与复制](index.html) · [提交清单 CSV](submission.csv) · [原始证据路径和校验值](evidence/official.json)

![本轮对照和提交分组](summary.png)

同卡对照官方原版与 19 项组合版。5 份已开 PR 的回归套件通过 328/328，14 份候选补丁均完成针对性验证。

**实测范围**　P800/KL3 同卡、独立缓存。U24 和 M139 在同一进程分别切换两版设备库，交替测量 20 轮。N01 按 31 次图回放取中位数。另完成 129 项主机测试、107 个离线编译和 18 组激活表回放。套件有重叠，分别列数。未进行整模评测。

本轮整理了 17 份 Issue、14 份 PR 和 2 份跟帖。U14 依赖 U13。F17 沿用 #1248，目标分支已含 #1643 时改用兼容补丁。M124、M128、D05 暂缓。

## 已开 PR（5）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| F21<br>[Issue #1458](https://github.com/flagos-ai/FlagTree/issues/1458) [PR #1465](https://github.com/flagos-ai/FlagTree/pull/1465) [已发补丁](published/F21.patch) | SDNN 拆分一维读取时丢掉取模，跨行升精度还会漏读。 | 周期 7 和 17 读到了错误的偏置值，程序仍正常返回。 | 拆分前记录周期，跨周期分段搬运，跨行同步推进读写偏移。 | 周期 7、17、32 的错值数从 12、2、0 降至全 0。回归 231 项通过。 |
| F22<br>[Issue #1640](https://github.com/flagos-ai/FlagTree/issues/1640) [PR #1641](https://github.com/flagos-ai/FlagTree/pull/1641) [已发补丁](published/F22.patch) | 广播常量折叠前没有比较元素类型。 | 标量常量广播到向量时触发 resizeSplat 断言，编译中止。 | 元素类型不同时保留广播，类型一致时才折叠。 | 两份合法 IR 均触发断言 → 两份均完成优化并通过校验。 |
| F24<br>[Issue #1642](https://github.com/flagos-ai/FlagTree/issues/1642) [PR #1643](https://github.com/flagos-ai/FlagTree/pull/1643) [已发补丁](published/F24.patch) | KL3 的部分 BF16 写回直接截断，宽块路径还会改变舍入点。 | 中点舍入错误，部分 NaN 会变成无穷。 | 固定舍入位置，按就近取偶写回，单独保留 NaN 分类。 | BF16 写回 1/9 → 9/9。含共享计算的回归共 59 项通过。 |
| N01<br>[Issue #1645](https://github.com/flagos-ai/FlagTree/issues/1645) [PR #1646](https://github.com/flagos-ai/FlagTree/pull/1646) [已发补丁](published/N01.patch) | KL3 逐通道提取和拼接向量指数。 | Add + Softmax 产生大量提取指令，图回放耗时增加。 | 在每核私有内存中分组处理指数，复用有序比较掩码。 | Add + Softmax 回放中位耗时 187.23 → 114.29 µs，同轮 eager 77.29 µs。向量提取指令 1,138 → 2 条。 |
| U07<br>[Issue #1651](https://github.com/flagos-ai/FlagTree/issues/1651) [PR #1652](https://github.com/flagos-ai/FlagTree/pull/1652) [已发补丁](published/U07.patch) | SDNN 缺少 SiLU 表项，缓存键也遗漏了插值步长。 | 首次编译报 KeyError，扩大输入范围后还会产生外推误差。 | 注册 SiLU，缓存键加入步长，宽区间 FP32 使用 x × sigmoid(x)。 | SiLU 用例 0/2 → 2/2。区间 [−3, 3] 的 65,536 个输入最大绝对误差 1.967×10⁻⁵。 |

## 候选 PR（14）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| D03<br>[Issue](drafts/D03/issue.md) [PR](drafts/D03/pr.md) [补丁](drafts/D03/changes.patch) [复现包](drafts/D03/D03-repro.zip) | JIT 在求值前用 grid 回调对象建立缓存键。 | 新回调即使返回相同网格，也会重复创建缓存项。 | 绑定参数后只求值一次，按网格维度缓存和发射。 | 8 次预热的缓存项数从 5 降至 1，缓存与发射回归 0/6 → 6/6。 |
| U24<br>[Issue](drafts/U24/issue.md) [PR](drafts/U24/pr.md) [补丁](drafts/U24/changes.patch) [复现包](drafts/U24/U24-repro.zip) | KL3 公开的 FP32 exp2 在常用区间执行软件双精度运算，正溢出分支也有误。 | SiLU 明显变慢，正溢出返回零。 | 常用区间改用 FP32 多项式，正溢出返回正无穷，边界继续查表。 | 589,848 个输入中的分类错误从 9,218 降至 0，最大有限误差 1 ULP。419 万元素 SiLU 中位耗时 15.573 → 0.794 ms，20/20 轮更快。 |
| M139<br>[Issue](drafts/M139/issue.md) [PR](drafts/M139/pr.md) [补丁](drafts/M139/changes.patch) [复现包](drafts/M139/M139-repro.zip) | 标量 erf 倒数表达式中的双精度常量触发软件除法。 | 计算耗时增加，负零变成正零。 | 改用 FP32 常量，零输入原样返回，同时核对误差上限。 | 恢复负零。中位耗时 319.79 → 278.54 µs。相对 CPU FP64 的最大绝对误差从 3.03×10⁻⁷ 增至 4.49×10⁻⁷，低于用例上限 6×10⁻⁷。 |
| U05<br>[Issue](drafts/U05/issue.md) [PR](drafts/U05/pr.md) [补丁](drafts/U05/changes.patch) [复现包](drafts/U05/U05-repro.zip) | FP32 tanh 的指数商在饱和区溢出，在零附近相减丢失精度。 | 大输入可能得到 NaN，极小值或负零丢失。 | 饱和时返回带符号的 1，极小值原样返回，小幅向量用五次多项式。 | 标量与向量的饱和、小输入和带符号零用例 0/4 → 4/4。 |
| F17<br>[Issue #1248](https://github.com/flagos-ai/FlagTree/issues/1248) [PR](drafts/F17/pr.md) [补丁](drafts/F17/changes.patch) [#1643 后](variants/F17-after-1643.patch) [复现包](drafts/F17/F17-repro.zip) | cluster 路径把 FP32 exp2 编译成自然指数。 | 输入 3 得到 20.085537，预期为 8。 | 改为 exp(x × ln 2)。只处理 #1248 的底数错误。 | exp2(3) 从 20.085537 修正为 8。块长 256 和 8192 均通过。 |
| U12<br>[Issue](drafts/U12/issue.md) [PR](drafts/U12/pr.md) [补丁](drafts/U12/changes.patch) [复现包](drafts/U12/U12-repro.zip) | P800 后端把 SM86 兼容参数当作 XPU 架构号。 | LLVM 找不到 xpu86，内核无法编译。 | 确认活动设备为 KL3 后，将兼容参数解析为驱动返回的目标。 | SM86 入口从编译失败变为成功。两种入口均解析为 KL3，求和均为 561。 |
| U13<br>[Issue](drafts/U13/issue.md) [PR](drafts/U13/pr.md) [补丁](drafts/U13/changes.patch) [复现包](drafts/U13/U13-repro.zip) | XPU 转 LLVM 时漏掉核内创建的张量描述符。 | 带行距和列偏移的 BF16 复制无法编译。 | 转换描述符基址，DMA 保留范围、行距与偏移。 | 原版编译失败。组合版复制的 15×128 个元素逐项一致，区域外哨兵完好。 |
| U14<br>[Issue](drafts/U14/issue.md) [PR](drafts/U14/pr.md) [增量](drafts/U14/after-U13.patch) [复现包](drafts/U14/U14-repro.zip) | TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。 | Bias + GELU 使用普通指针读写时，类型检查失败。 | 先合入 U13，再用描述符 DMA 暂存满足对齐条件的二维块。 | 两种形状的读写用例 2/8 → 8/8，另有 11 项编译检查通过。 |
| U27a<br>[Issue](drafts/U27a/issue.md) [PR](drafts/U27a/pr.md) [补丁](drafts/U27a/changes.patch) [复现包](drafts/U27a/U27a-repro.zip) | 生成标量 GEP 时丢失了流水缓冲区的地址空间。 | 每核 32 字节、三级流水的归约无法编译。 | 生成地址时沿用当前轮转缓冲区的 LLVM 指针类型。 | 通过数 5/6 → 6/6。每种配置的 64 个行和均正确。 |
| M09<br>[Issue](drafts/M09/issue.md) [PR](drafts/M09/pr.md) [补丁](drafts/M09/changes.patch) [复现包](drafts/M09/M09-repro.zip) | 缓存和 ELF 转换都使用完整内核名作为文件名。 | 长入口名超过文件名限制，编译或发射失败。 | 超长符号改用短前缀与 SHA-256 摘要，元数据保留原名。 | 三种内核名编译并发射 1/3 → 3/3。每个内核的 128 个输出均正确。 |
| U20<br>[Issue](drafts/U20/issue.md) [PR](drafts/U20/pr.md) [补丁](drafts/U20/changes.patch) [复现包](drafts/U20/U20-repro.zip) | 教程前向直接累加带大偏置的 FP32 输入。 | 均值误差传入方差和归一化结果。 | 先按行减去首元素，再计算均值和方差，保存均值时加回偏移。 | 对照 CPU FP64，恒等仿射下 524,288 个值中超差数 191 → 0。随机仿射两版均为 0。 |
| U26e<br>[Issue](drafts/U26e/issue.md) [PR](drafts/U26e/pr.md) [补丁](drafts/U26e/changes.patch) [复现包](drafts/U26e/U26e-repro.zip) | 沿轴 0 归约时，编译器错误折叠了应保留的列。 | 8×1024 输入的 1024 个列和被压成 128 个槽，布局校验失败。 | 只折叠归约轴，按每核实际槽位分配缓存，对齐 DMA 与索引布局。 | 普通归约通过数 6/48 → 48/48。原例 131,072 个列和全对，输入与哨兵完好。含 TLE 和缓存检查共 144/144。 |
| U26b<br>[Issue](drafts/U26b/issue.md) [PR](drafts/U26b/pr.md) [补丁](drafts/U26b/changes.patch) [复现包](drafts/U26b/U26b-repro.zip) | 私有内存指针换布局后，掩码和回填值仍沿用旧布局。 | 掩码读取可能编译失败，或为无效位置返回错误值。 | 同步转换掩码和回填值，逐元素读取保留条件选择。 | 掩码读取检查 0/13 → 13/13，原例 8 种配置均无错行。 |
| U26c<br>[Issue](drafts/U26c/issue.md) [PR](drafts/U26c/pr.md) [补丁](drafts/U26c/changes.patch) [复现包](drafts/U26c/U26c-repro.zip) | 短 DMA 只写有效前缀，忽略描述符指定的尾部填充。 | FP16 和 BF16 行和会混入上次留下的数据。 | 等短搬运完成，按描述符设置用零或 NaN 补齐尾部。 | FP16 和 BF16 各从 600 个错行降至 0，填充回归 7/29 → 29/29。 |

## 仅 Issue（4）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| U06<br>[Issue](drafts/U06/issue.md) [复现包](drafts/U06/U06-repro.zip) | SDNN 归约结果紧密存放，消费者却按固定行距取值。 | 多行仿射 LayerNorm 可能取错行或复用首行分母。 | 统一行布局，按行取分母，再核对单行和乘倒数变体。 | 原版 SDNN 最大绝对误差 11.80043，cluster 为 1.91×10⁻⁶。组合版仍有错值。 |
| U08a<br>[Issue](drafts/U08a/issue.md) [复现包](drafts/U08a/U08a-repro.zip) | 在线 Softmax 的循环结果丢失了行索引来源。 | 地址计算两侧布局不同，CoreTiling 在 tt.addptr 失败。 | 从输出指针追踪行索引。临时可将循环状态保留为二维。 | 两版的原始 IR 均在 tt.addptr 报布局错误，二维分母对照均无超差。 |
| U29c<br>[Issue](drafts/U29c/issue.md) [复现包](drafts/U29c/U29c-repro.zip) | 构建选错设备库，SDNN 逐行标量运算另有布局偏差。 | 原式缺少 math_rsqrt，换成 1/sqrt 后仍算错。 | 链接匹配的设备库，再修正行缓冲布局和逐行广播。 | 两版均缺 math_rsqrt。原版换用 1/sqrt 后有 456,251 项超差，cluster 原式为 0。 |
| U19<br>[Issue](drafts/U19/issue.md) [复现包](drafts/U19/U19-repro.zip) | 独立 FP32 sigmoid 的数据搬运和 JIT 发射有额外开销。 | 同卡对照中，输出一致，调用耗时高于 eager。 | 先分开测量内核与发射成本，再评估连续输入的双缓冲预取。 | 419 万元素，含 JIT 调用中位耗时 101.38 → 111.21 µs，同轮 eager 分别为 66.60 和 71.30 µs。两版输出均一致。 |

## 跟帖（2）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| U16<br>[Issue #1111](https://github.com/flagos-ai/FlagTree/issues/1111) [跟帖](drafts/U16/comment.md) [复现包](drafts/U16/U16-repro.zip) | XPU 的 DSA 命名空间未导出 local_ptr。 | 按通用文档调用该属性会失败。 | 在 #1111 补充后端适用范围，读写语义需另验。 | 两版均能导入 XPU DSA，均未导出 local_ptr。 |
| U09<br>[PR #1797](https://github.com/flagos-ai/FlagTree/pull/1797) [跟帖](drafts/U09/comment.md) [复现包](drafts/U09/U09-repro.zip) | 切片后的条件分支曾使用不一致的结果布局。 | Add + LayerNorm 的分支合流无法通过校验。 | 沿用已合并的 #1797，补充原始和交换分支的完整网格结果。 | 两版各自的 3 份原始和 3 份交换分支测试均通过全网格比对，哨兵未被改写。 |

## 暂缓（3）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| M124<br>[待复核补丁](hold/M124/review.patch) | 标量写回把行内两列当成两行。 | 写入可能越过本地缓冲区并覆盖输出指针。 | 读写共用列窗口公式，跨行才增加行距。先与 #1643 对齐。 | 可单独应用，与 #1643 冲突。未纳入组合，实机待复核。 |
| M128<br>[PR #1720](https://github.com/flagos-ai/FlagTree/pull/1720) [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) [待复核补丁](hold/M128/review.patch) | 带掩码的搬运把值排入连续槽，读取又使用全局步幅。 | 读错槽位，未选中的位置还可能覆盖回填值。 | 保留全局地址，本地步幅设为 1。先与 #1720、#1954 核对谓词处理。 | 可单独应用。未纳入组合，谓词和跨列步幅待实机复核。 |
| D05<br>[Issue #1962](https://github.com/flagos-ai/FlagTree/issues/1962) [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) [待复核补丁](hold/D05/review.patch) | 窄块搬运只检查行，未排除不负责目标列的核心。 | 一个 8×8 块会多写每行相邻的 24 个位置。 | 发起 DMA 前同时检查行列归属，补测跨精度切片。 | 可单独应用。未纳入组合。历史 8×8 用例额外写入从 192 项降至 0。 |

## 不新提（3）

| 编号 | 问题定位 | 错误后果 | 如何解决 | 验证结果 |
|---|---|---|---|---|
| F20<br>[PR #1709](https://github.com/flagos-ai/FlagTree/pull/1709) | 编译器将多类失败统一包装成片上内存不足。 | 真实的 tt.store 类型错误被掩盖。 | 沿用已合并的 #1709，保留底层诊断。 | 两版均有 3 份 IR 通过，另 1 份准确报告 tt.store 类型错误。 |
| N04 | 旧打包检查只看静态清单，未覆盖构建时收集。 | 将已打入 wheel 的 LLVM 19 链接器误判为缺失。 | 按两种收集时序检查 wheel 实际内容，撤回补丁。 | 沿用历史打包回执，4/4 在 wheel 找到链接器。本次未重打包。 |
| M58 | 周期掩码跨逻辑行时可能退化为逐元素搬运。 | 额外搬运可能拖慢注意力内核。 | 只对能证明连续的区间分段搬运，移植后做同版计时。 | 原版和组合版生成的 8,728 字节设备程序相同，未测性能。 |

## 验证范围

在 [HTML 页面](index.html) 中按编号筛选，打开正文即可复制标题和内容。提交时仅附对应的复现 ZIP。20 份附件均已解压，36 个 Python 文件通过语法检查，pytest 收集到 224 项测试。收集数量不计入通过数。

在干净的官方源码副本上构建原版，依次应用 5 份已开 PR 和 14 份候选补丁后重编。两版分别校验源码树、动态库与设备库。组合结果只说明合用时的行为。单个补丁独立结果见[历史回执](evidence/history.json)。

离线检查使用主机 LLVM 22 与 XTDK LLVM 19。D03、U12 的离线检查模拟 KL3 驱动。U05、U24、M139 的 CPU 诊断直接提取两版标量实现，外部数学函数用主机标准库。U20 的解释器对照采用同输入 CPU FP64 参考。离线测试与正式整模精度、性能验收分开。

从原版单独审阅候选时按 [main.series](main.series) 的顺序应用。在已叠加 5 份 PR 的版本上使用 [after-five.series](after-five.series)。这两组顺序已分别核对 Git 树。

GitHub 快照取自 2026-12-15 13:11（北京）。[开放项目](github-open.csv)含 137 个 Issue、161 个 PR，其中 39 个草稿。[20 项 CI](workflows.csv) 仍待批准。另附[本地索引](local-index.csv)和[其他目标](other-targets.csv)。本轮未向 GitHub 写入。
