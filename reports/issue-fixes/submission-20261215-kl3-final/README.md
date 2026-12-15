# FlagTree P800 KL3 提交包 · 2026-12-15 终审

[审阅与复制](index.html)　[342 个编号](screening.csv)　[113 份原稿去向](draft-audit.csv)　[本次修订](changes.md)　[PR 与补丁](pr-patches.md)　[兼容顺序](compatibility.md)　[验证清单](results.csv)

```mermaid
flowchart LR
 A[19:05 原稿 113] --> B[两份并入跨列主题]
 B --> C[终审 111]
 C --> D[新 Issue 58 · 新 PR 37]
 C --> E[更新 12 · 厂商 2]
 C --> F[待复核 2]
```

**可新提交的稿件共 95 份。** 另有 12 份更新稿、2 份厂商稿、2 份待复核稿。共 67 份 Issue 类与 44 份 PR 类文案。不同问题可共用一个 PR，目录计数以实际文件去重。74 条主题记录保留合并和撤回项。完整编号表采用互斥主去向，M198 的 Issue 可提，PR 留待复核。

| 需复核 | 已有证据 | 还缺什么 |
|---|---|---|
| [M159 Issue](review/M159-issue.md) | 历史运行库 4 个长输入展开失败。当前加 U12 的最终输出通过 | 同一融合核的失败 IR 与当前运行库对照 |
| [M198 PR](review/M198-pr.md) | 独立缓存变换 78/78，实卡读写 0/12。旧组合读写 12/12 | 含 CorrectRows 的最终组合数值和保护区回执 |

另有 11 个编号待补反例，未生成新稿。F18、F19、F32、F33、U08b、U15、U26a、U27b、U28、N25、M58 的缺口见逐号表。

## 验证口径

- 基线 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。复用了 19:05 包的 227 条运行记录、12 份后续设备回执和 5 份有模型结果的 MiniLM 回执。一次运行库缺失单列。设备回执复核包括源文件、构建指纹和原生日志核对。未新上卡，未访问 GitHub。原始失败和中止都保留。回执退出码与数值验收分开。
- 新增 9 项主机检查，含两个构建图、三项文件复制、四项 ABI 配置预期。重新计算 77 个子集，检查 6,081 条逐例记录、409 个输入引用与 117 份去重内容。归档 19 项组合另有 328 项套件回归。统计含重叠，不能相加作为实卡通过率。
- [跨列与上游关系](overlap.md)　[MiniLM 候选与输出](MiniLM.md)　[D05 与 M175](D05-M175.md)　[LayerNorm](LayerNorm.md)。离线检查、编译生成、实卡和整模任务分别判读。未新增正式任务精度验收或性能结论。
- [逐测试结果](evidence/test-results.csv) 对应 [输入清单](evidence/test-inputs.csv)。[实测输入 ZIP](evidence/sources.zip) 按 SHA-256 取文件，使用清单的 job 和 name 恢复原名。[回执 ZIP](evidence/receipts.zip) 保留逻辑路径。公开复现包仅用于相应正文命令。内部归档含本地路径，用于本地核验。
- [原索引凭据](evidence/references.json) 回读了终审前 6,745 个本地文件和 690 份历史稿，另有 51 个外部引用未访问。[上游存档](evidence/upstream.csv) 按编号去重 312 条。只说明存档时的关联，无法排除其后的上游变化。F21、F22、F24、N01、U07 沿用原 Issue 和 PR。F17 只补 #1248 底数，D05 只补 #1962 示例。U09 仅加 #1797 回归，U16 与 Ascend 的 #1111 分开。U24 是设备库入口。U33 针对关键字和缓存身份，未将 #1861 常量特化视为同一修订。
- [全部补丁指纹](evidence/patch-audit.csv)　[逐对冲突](evidence/pr-pairs.csv)　[主机检查](evidence/host.json)　[设备回收](evidence/recovery.json)　[完整校验清单](SHA256SUMS)。运行设备命令前需使用隔离环境并依次确认空闲、租约与原生自检。测试结论限于所列树和用例。

| 编号去向 | 数量 |
|---|---:|
| 本地集成 | 115 |
| 新提交稿 | 59 |
| 模型与评测 | 57 |
| 其他项目 | 36 |
| 环境与工具 | 35 |
| 并入关联项 | 14 |
| 待补反例 | 11 |
| 已有上游编号 | 8 |
| 不提交 | 2 |
| 上游已处理 | 2 |
| 待复核 | 2 |
| 厂商提案 | 1 |

## 稿件目录

| 编号 | 主题 | 处置 | Issue | PR | 证据 |
|---|---|---|---|---|---|
| F17 | exp2 的底数错误 | 更新 Issue 与新 PR | [Issue](updates/F17-issue.md) | [PR](prs/F17-pr.md) | [回执](evidence/F17.json) |
| F20 | 资源耗尽误报 | 不新提 | — | — | [回执](evidence/F20.json) |
| F21 | 一维读取丢失取模 | 更新已有 | [Issue](updates/F21-issue.md) | [PR](updates/F21-pr.md) | [回执](evidence/F21.json) |
| F22 | 广播常量折叠断言 | 更新已有 | [Issue](updates/F22-issue.md) | [PR](updates/F22-pr.md) | [回执](evidence/F22.json) |
| F24 | BF16 舍入与 NaN | 更新已有 | [Issue](updates/F24-issue.md) | [PR](updates/F24-pr.md) | [回执](evidence/F24.json) |
| F28 | 原生 FP32 LayerNorm 方差相消 | 厂商提案 | [Issue](vendor/F28-issue.md) | [PR](vendor/F28-pr.md) | [回执](evidence/F28.json) |
| U05 | tanh 饱和与负零 | 可提交 | [Issue](issues/U05-issue.md) | [PR](prs/U05-pr.md) | [回执](evidence/U05.json) |
| U06 | 多行 LayerNorm 取错分母 | 可提交 | [Issue](issues/U06-issue.md) | [PR](prs/sdnn-pr.md) | [回执](evidence/U06.json) |
| U07 | SiLU 查表失败 | 更新已有 | [Issue](updates/U07-issue.md) | [PR](updates/U07-pr.md) | [回执](evidence/U07.json) |
| U08a | 在线 Softmax 布局冲突 | 可提交 | [Issue](issues/U08a-issue.md) | [PR](prs/U08a-pr.md) | [回执](evidence/U08a.json) |
| U09 | 分支互换缺少回归 | 只提 PR | — | [PR](prs/U09-pr.md) | [回执](evidence/U09.json) |
| U12 | SM86 兼容入口 | 可提交 | [Issue](issues/U12-issue.md) | [PR](prs/U12-pr.md) | [回执](evidence/U12.json) |
| U13 | 核内 BF16 描述符 | 可提交 | [Issue](issues/U13-issue.md) | [PR](prs/U13-pr.md) | [回执](evidence/U13.json) |
| U14 | TLE 读写 BF16 指针 | 可提交 | [Issue](issues/U14-issue.md) | [PR](prs/U14-pr.md) | [回执](evidence/U14.json) |
| U16 | DSA 本地指针缺失 | 只提 PR | — | [PR](prs/U16-pr.md) | [回执](evidence/U16.json) |
| U19 | 独立 sigmoid 慢于 eager | 可提交 | [Issue](issues/U19-issue.md) | [PR](prs/U19-pr.md) | [回执](evidence/U19.json) |
| U20 | LayerNorm 高偏置误差 | 可提交 | [Issue](issues/U20-issue.md) | [PR](prs/U20-pr.md) | [回执](evidence/U20.json) |
| U24 | FP32 exp2 溢出与耗时 | 可提交 | [Issue](issues/U24-issue.md) | [PR](prs/U24-pr.md) | [回执](evidence/U24.json) |
| U26b | 掩码读取的布局错位 | 可提交 | [Issue](issues/U26b-issue.md) | [PR](prs/U26b-pr.md) | [回执](evidence/U26b.json) |
| U26c | 短 DMA 尾部未填充 | 可提交 | [Issue](issues/U26c-issue.md) | [PR](prs/U26c-pr.md) | [回执](evidence/U26c.json) |
| U26e | 逐列归约丢失输出列 | 可提交 | [Issue](issues/U26e-issue.md) | [PR](prs/U26e-pr.md) | [回执](evidence/U26e.json) |
| U27a | 三级流水的地址空间 | 可提交 | [Issue](issues/U27a-issue.md) | [PR](prs/U27a-pr.md) | [回执](evidence/U27a.json) |
| U29c | 归一化链接失败与错值 | 可提交 | [Issue](issues/U29c-issue.md) | [PR](prs/sdnn-pr.md) | [回执](evidence/U29c.json) |
| N01 | 向量指数逐通道取数 | 更新已有 | [Issue](updates/N01-issue.md) | [PR](updates/N01-pr.md) | [回执](evidence/N01.json) |
| N04 | 链接器缺失误判 | 不新提 | — | — | [回执](evidence/N04.json) |
| D03 | 等价网格重复编译 | 可提交 | [Issue](issues/D03-issue.md) | [PR](prs/D03-pr.md) | [回执](evidence/D03.json) |
| D05 | 窄块多写，扫描丢失周期性掩码 | 更新 Issue 与新 PR | [Issue](updates/D05-issue.md) | [PR](prs/D05-pr.md) | [回执](evidence/D05.json) |
| M09 | 内核名过长 | 可提交 | [Issue](issues/M09-issue.md) | [PR](prs/M09-pr.md) | [回执](evidence/M09.json) |
| M31 | 三维 Softmax 单元素索引形状冲突 | 可提交 | [Issue](issues/M31-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M31.json) |
| M32 | 循环布尔归约无法使用大分块 | 可提交 | [Issue](issues/M32-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M32.json) |
| M58 | 周期掩码搬运开销 | 不新提 | — | — | [回执](evidence/M58.json) |
| M68 | 短行逐点核分配了过多列核心 | 可提交 | [Issue](issues/M68-issue.md) | [PR](prs/M68-pr.md) | [回执](evidence/M68.json) |
| M103 | Welford 展开后的常量形状不一致 | 可提交 | [Issue](issues/M103-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M103.json) |
| M119 | Welford 循环跨区域引用无效值 | 可提交 | [Issue](issues/M119-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M119.json) |
| M124 | 多行 Softmax 写回越界 | 可提交 | [Issue](issues/M124-issue.md) | [PR](prs/M124-pr.md) | [回执](evidence/M124.json) |
| M128 | 跨列掩码与未知行距读取 | 可提交 | [Issue](issues/M128-issue.md) | [PR](prs/M128-pr.md) | [回执](evidence/M128.json) |
| M129 | 有填充的投影输入被当成连续搬运 | 并入 M128 | [Issue](issues/M128-issue.md) | [PR](prs/M128-pr.md) | [回执](evidence/M129.json) |
| M135 | 二分查找展开后循环状态宽度冲突 | 可提交 | [Issue](issues/M135-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M135.json) |
| M139 | 标量 erf 的负零与耗时 | 可提交 | [Issue](issues/M139-issue.md) | [PR](prs/M139-pr.md) | [回执](evidence/M139.json) |
| M140 | 连续归约错误复用共享累加器 | 可提交 | [Issue](issues/M140-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M140.json) |
| M141 | 三维 ExpandDims 保留整宽来源 | 可提交 | [Issue](issues/M141-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M141.json) |
| U33 | 预热后关键字调用重复绑定 | 可提交 | [Issue](issues/U33-issue.md) | [PR](prs/U33-pr.md) | [回执](evidence/U33.json) |
| U34 | 网格代理复用过期的核 | 可提交 | [Issue](issues/U34-issue.md) | [PR](prs/U33-pr.md) | [回执](evidence/U34.json) |
| U35 | 预编译回调访问缺失选项 | 可提交 | [Issue](issues/U35-issue.md) | [PR](prs/U33-pr.md) | [回执](evidence/U35.json) |
| U36 | JIT 常量类型与零符号发生键冲突 | 可提交 | [Issue](issues/U36-issue.md) | [PR](prs/U33-pr.md) | [回执](evidence/U36.json) |
| U38 | 主机描述符直接读写未降层 | 可提交 | [Issue](issues/U38-issue.md) | [PR](prs/U38-pr.md) | [回执](evidence/U38.json) |
| U37 | 构造标量时丢失负零 | 可提交 | [Issue](issues/U37-issue.md) | [PR](prs/U37-pr.md) | [回执](evidence/U37.json) |
| U39 | 逐元素取负丢失零符号 | 可提交 | [Issue](issues/U39-issue.md) | [PR](prs/words-pr.md) | [回执](evidence/U39.json) |
| U40 | SDNN 填充 BF16 常量失败 | 可提交 | [Issue](issues/U40-issue.md) | [PR](prs/rounding-pr.md) | [回执](evidence/U40.json) |
| U42 | BF16 字面量被提前截断 | 可提交 | [Issue](issues/U42-issue.md) | [PR](prs/rounding-pr.md) | [回执](evidence/U42.json) |
| M156 | 转置后保留 47 列时连续拷贝读错 | 并入 M128 | [Issue](issues/M128-issue.md) | [PR](prs/M128-pr.md) | [回执](evidence/M156.json) |
| M158 | MiniLM 双归约候选在 128 行分块下算错 | 可提交 | [Issue](issues/M158-issue.md) | — | [回执](evidence/M158.json) |
| M159 | 历史运行库拒绝长序列双归约切片 | 需复核 | [Issue](review/M159-issue.md) | — | [回执](evidence/M159.json) |
| U44 | BF16 位重解释前被拓宽 | 可提交 | [Issue](issues/U44-issue.md) | [PR](prs/words-pr.md) | [回执](evidence/U44.json) |
| M168 | 缓冲预算重试复用已降层模块 | 可提交 | [Issue](issues/M168-issue.md) | [PR](prs/M168-pr.md) | [回执](evidence/M168.json) |
| M169 | 去掉单元素维度后无法推导布局 | 可提交 | [Issue](issues/M169-issue.md) | [PR](prs/loops-pr.md) | [回执](evidence/M169.json) |
| M171 | 导入的等宽张量位转换被拒绝 | 可提交 | [Issue](issues/M171-issue.md) | [PR](prs/words-pr.md) | [回执](evidence/M171.json) |
| M172 | SDNN 无法降低掩码单样本 Welford | 可提交 | [Issue](issues/M172-issue.md) | [PR](prs/rounding-pr.md) | [回执](evidence/M172.json) |
| M173 | 单元素选择的常量真分支使编译退出 | 可提交 | [Issue](issues/M173-issue.md) | [PR](prs/rounding-pr.md) | [回执](evidence/M173.json) |
| M174 | KL3 低精度数学函数缺少重载 | 可提交 | [Issue](issues/M174-issue.md) | [PR](prs/M174-pr.md) | [回执](evidence/M174.json) |
| M175 | 尾块 Welford 多计空核 | 可提交 | [Issue](issues/M175-issue.md) | [PR](prs/M175-pr.md) | [回执](evidence/M175.json) |
| M176 | 跨核同步事件编号超限 | 可提交 | [Issue](issues/M176-issue.md) | [PR](prs/sdnn-pr.md) | [回执](evidence/M176.json) |
| M179 | 同核不同引擎缺少统计完成依赖 | 可提交 | [Issue](issues/M179-issue.md) | [PR](prs/sdnn-pr.md) | [回执](evidence/M179.json) |
| M180 | 掩码样本复用时覆盖二阶矩输入 | 可提交 | [Issue](issues/M180-issue.md) | [PR](prs/rounding-pr.md) | [回执](evidence/M180.json) |
| M188 | 旧 SDNN 依赖对 INT32 复制执行转换 | 可提交 | [Issue](issues/M188-issue.md) | [PR](prs/M188-pr.md) | [回执](evidence/M188.json) |
| M189 | XPU 分析目标缺少生成步骤依赖 | 可提交 | [Issue](issues/M189-issue.md) | [PR](prs/M189-pr.md) | [回执](evidence/M189.json) |
| M190 | SDNN 不支持同类型 INT64 搬运 | 可提交 | [Issue](issues/M190-issue.md) | [PR](prs/sdnn-pr.md) | [回执](evidence/M190.json) |
| M192 | FP16 标量 tanh 触发地址未对齐 | 可提交 | [Issue](issues/M192-issue.md) | [PR](prs/M174-pr.md) | [回执](evidence/M192.json) |
| M193 | hvtanh 两个半向量误用余弦 | 可提交 | [Issue](issues/M193-issue.md) | [PR](prs/M174-pr.md) | [回执](evidence/M193.json) |
| M194 | TLE raw 晚链接混入两套目标库 | 可提交 | [Issue](issues/M194-issue.md) | [PR](prs/M194-pr.md) | [回执](evidence/M194.json) |
| M197 | 短行向量宽度与跨行掩码写回 | 可提交 | [Issue](issues/M197-issue.md) | [PR](prs/M197-pr.md) | [回执](evidence/M197.json) |
| M198 | 同址加载合并使旋转后的 K 全零 | Issue 可提，PR 待复核 | [Issue](issues/M198-issue.md) | [PR](review/M198-pr.md) | [回执](evidence/M198.json) |
| M202 | 解释器忽略显式向零舍入 | 可提交 | [Issue](issues/M202-issue.md) | [PR](prs/M202-pr.md) | [回执](evidence/M202.json) |
| M203 | FP64 写回 BF16 时发生二次舍入 | 可提交 | [Issue](issues/M203-issue.md) | [PR](prs/M202-pr.md) | [回执](evidence/M203.json) |
