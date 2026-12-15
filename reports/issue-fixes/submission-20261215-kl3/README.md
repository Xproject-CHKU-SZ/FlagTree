# FlagTree-official · P800 Issue 与 PR 提交稿

[打开本地审阅页](index.html)　·　[复核变化](changes.md)　·　[全量筛查](screening.csv)　·　[PR 对应补丁](pr-patches.md)　·　[补丁兼容](compatibility.md)　·　[D05 与 M175](D05-M175.md)　·　[LayerNorm](LayerNorm.md)

2026-12-15。使用本地官方主线 [c4133920e](https://github.com/flagos-ai/FlagTree/commit/c4133920ea8851ec60f756f3c8b2a75425b7c778)，P800 KL3，Torch 2.9.0+cu129，Triton 3.6.0。本地 342 条记录分流为 74 个重点主题及其余处置。未修改官方检出目录，未向 GitHub 推送。

| 可操作的文件 | 数量 | 用法 |
|---|---:|---|
| 新 Issue | 56 | 复制标题、正文和对应复现包 |
| 新 PR | 36 | 同组共用一份 PR，按兼容表选补丁 |
| 已有帖更新 | 12 | 仅回填原编号，含 #1248、#1962 的补充 |
| 待复核稿 | 7 | 复现不完整、数值仍失败或需排查上游重复 |
| 厂商稿 | 2 | 单列 XDNN 与 XPyTorch，附独立 FP32 原型 |

## 验证边界

- 原版与 19 项组合版共 66 次独立运行，每次使用独立缓存。五项既有 PR 的组合套件共 328 项通过，含主机编译和设备检查。不能据此断言每份 PR 都独立通过。
- D05 的窄块、M175 的尾块计数和跨列 DMA 分开计分。兼容组合扫描 28/28，尾块归约 42/42，空核专项 18/18，跨列与行距 221/221。
- 原版整数搬运及两次主机编译进程提前退出，缺少逐项回执，不计通过率。每组原始运行、信号和输入摘要保存在 [验证清单](evidence/summary.json)。门槛不同或测试有交集的组不相加。
- 这里验证编译、算子、教程或独立 SDK 原型。未运行整模任务评分，未更改整模通过数。公开复现包不含原模型权重和私有运行日志。
- 原稿来源为本地 GitHub 存档。新建前先看相关原帖，已有编号直接更新。打开各自 Markdown 即可获取可复制正文，第一行为标题。网页把补丁、复现包与正文分栏。

## 回填已有 Issue 或 PR

| 编号 | 类型 | 提交稿 |
|---|---|---|
| D05 | Issue #1962 | [[XPU] 补充 #1962 的窄块越界与带孔扫描复现](updates/D05-issue.md) |
| F21 | Issue #1458 | [[XPU] P800 SDNN 一维读取丢失取模，跨周期后读错数据](updates/F21-issue.md) |
| F21 | PR #1465 | [[BACKEND] Preserve wraparound in P800 SDNN rank-1 loads](updates/F21-pr.md) |
| F22 | Issue #1640 | [[XPU] 广播常量折叠时元素类型不匹配，导致在线 Softmax 编译中止](updates/F22-issue.md) |
| F22 | PR #1641 | [[BACKEND] Check element types before folding XPU broadcast constants](updates/F22-pr.md) |
| F24 | Issue #1642 | [[XPU] P800 转换 BF16 时中点舍入错误，NaN 可能变成无穷](updates/F24-issue.md) |
| F24 | PR #1643 | [[BACKEND] Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores](updates/F24-pr.md) |
| N01 | Issue #1645 | [[XPU] KL3 计算 exp 时逐通道提取数据，拖慢 Add + Softmax](updates/N01-issue.md) |
| N01 | PR #1646 | [[BACKEND] Reduce lane extracts in KL3 FP32 vector exp](updates/N01-pr.md) |
| U07 | Issue #1651 | [[XPU] P800 SDNN 缺少 tt.silu 查表函数，SiLU 首次编译失败](updates/U07-issue.md) |
| U07 | PR #1652 | [[BACKEND] Fix SDNN SiLU table lookup and wide-input accuracy](updates/U07-pr.md) |
| F17 | Issue #1248 | [[XPU] 补充 #1248 的 FP32 exp2 底数错误复现](updates/F17-issue.md) |

## 新 Issue

| 编号 | 类型 | 提交稿 |
|---|---|---|
| M175 | Issue  | [[XPU] 尾块 Welford 在有效宽度 257 时误计 258 个样本](issues/M175-issue.md) |
| M124 | Issue  | [[XPU] 多行 Softmax 写回越界](issues/M124-issue.md) |
| U06 | Issue  | [[XPU SDNN] 相同输入的多行仿射 LayerNorm 与 eager FP32 严重偏离](issues/U06-issue.md) |
| U29c | Issue  | [[XPU SDNN] 归一化内核无法链接 math_rsqrt，替换表达式后仍有错值](issues/U29c-issue.md) |
| U08a | Issue  | [[XPU CoreTiling] 在线 Softmax 累计分母后，地址计算的布局验证失败](issues/U08a-issue.md) |
| U19 | Issue  | [[KL3] 419 万元素的独立 FP32 sigmoid 比同卡 Torch eager 慢](issues/U19-issue.md) |
| U20 | Issue  | [[Tutorial] FP32 LayerNorm 对高偏置输入的前向结果超差](issues/U20-issue.md) |
| U37 | Issue  | [[XPU] 构造标量时丢失负零](issues/U37-issue.md) |
| M197 | Issue  | [[XPU] 短行 FP16 向量化产生零宽张量](issues/M197-issue.md) |
| D03 | Issue  | [[XPU] 返回相同启动网格的新回调会重复创建编译缓存](issues/D03-issue.md) |
| U24 | Issue  | [[KL3] 公开 FP32 exp2 的双精度计算拖慢 SiLU，正溢出还会返回 0](issues/U24-issue.md) |
| M139 | Issue  | [[KL3] 标量 FP32 erf 使用软件双精度除法，增加 GELU 等调用的开销](issues/M139-issue.md) |
| U05 | Issue  | [[KL3] FP32 tanh 在饱和区返回 NaN，零附近丢失符号或有效位](issues/U05-issue.md) |
| U12 | Issue  | [[XPU] P800 上显式传入 SM86 兼容目标会选择不存在的 xpu86](issues/U12-issue.md) |
| U13 | Issue  | [[XPU] 核内构造描述符后，带行距的 BF16 DMA 复制无法编译](issues/U13-issue.md) |
| U14 | Issue  | [[XPU TLE] BF16 Bias + GELU 使用普通全局指针时在类型转换阶段失败](issues/U14-issue.md) |
| U27a | Issue  | [[KL3] 每核 32 字节、三级流水的归约生成错误地址空间的指针](issues/U27a-issue.md) |
| M09 | Issue  | [[XPU] 较长的内核入口名使汇编缓存和 ELF 转换报文件名过长](issues/M09-issue.md) |
| U26e | Issue  | [[XPU] 普通 8×1024 沿轴 0 归约被缩成 128 列，导致编译失败](issues/U26e-issue.md) |
| U26b | Issue  | [[XPU] 私有本地内存的掩码读取丢失布局与逐元素选择语义](issues/U26b-issue.md) |
| U26c | Issue  | [[XPU DMA] 行尾短拷贝留下旧数据，FP16/BF16 行和错误](issues/U26c-issue.md) |
| M168 | Issue  | [[XPU] 缓冲预算重试复用已降层模块](issues/M168-issue.md) |
| M202 | Issue  | [[XPU] 解释器忽略显式向零舍入](issues/M202-issue.md) |
| M203 | Issue  | [[XPU] FP64 写回 BF16 时发生二次舍入](issues/M203-issue.md) |
| M198 | Issue  | [[XPU] 同址加载合并使旋转后的 K 全零](issues/M198-issue.md) |
| U33 | Issue  | [[XPU] 预热后关键字调用重复绑定](issues/U33-issue.md) |
| U34 | Issue  | [[XPU] 网格代理复用过期的核](issues/U34-issue.md) |
| U35 | Issue  | [[XPU] 预编译回调访问缺失选项](issues/U35-issue.md) |
| U36 | Issue  | [[XPU] JIT 常量类型与零符号发生键冲突](issues/U36-issue.md) |
| M68 | Issue  | [[XPU] 短行逐点核分配了过多列核心](issues/M68-issue.md) |
| M31 | Issue  | [[XPU] 三维 Softmax 单元素索引形状冲突](issues/M31-issue.md) |
| M141 | Issue  | [[XPU] 三维 ExpandDims 保留整宽来源](issues/M141-issue.md) |
| M169 | Issue  | [[XPU] 去掉单元素维度后无法推导布局](issues/M169-issue.md) |
| M103 | Issue  | [[XPU] Welford 展开后的常量形状不一致](issues/M103-issue.md) |
| M119 | Issue  | [[XPU] Welford 循环跨区域引用无效值](issues/M119-issue.md) |
| M140 | Issue  | [[XPU] 连续归约错误复用共享累加器](issues/M140-issue.md) |
| M32 | Issue  | [[XPU] 循环布尔归约无法使用大分块](issues/M32-issue.md) |
| M135 | Issue  | [[XPU] 二分查找展开后循环状态宽度冲突](issues/M135-issue.md) |
| M174 | Issue  | [[XPU] KL3 低精度数学函数缺少重载](issues/M174-issue.md) |
| M192 | Issue  | [[XPU] FP16 标量 tanh 触发地址未对齐](issues/M192-issue.md) |
| M193 | Issue  | [[XPU] hvtanh 两个半向量误用余弦](issues/M193-issue.md) |
| M194 | Issue  | [[XPU] TLE raw 晚链接混入两套目标库](issues/M194-issue.md) |
| M189 | Issue  | [[XPU] XPU 分析目标缺少生成步骤依赖](issues/M189-issue.md) |
| M188 | Issue  | [[XPU] 旧 SDNN 依赖对 INT32 复制执行转换](issues/M188-issue.md) |
| U39 | Issue  | [[XPU] 逐元素取负丢失零符号](issues/U39-issue.md) |
| U44 | Issue  | [[XPU] BF16 位重解释前被拓宽](issues/U44-issue.md) |
| M171 | Issue  | [[XPU] 导入的等宽张量位转换被拒绝](issues/M171-issue.md) |
| U38 | Issue  | [[XPU] 主机描述符直接读写未降层](issues/U38-issue.md) |
| U40 | Issue  | [[XPU] SDNN 填充 BF16 常量失败](issues/U40-issue.md) |
| U42 | Issue  | [[XPU] BF16 字面量被提前截断](issues/U42-issue.md) |
| M172 | Issue  | [[XPU] SDNN 无法降低掩码单样本 Welford](issues/M172-issue.md) |
| M180 | Issue  | [[XPU] 掩码样本复用时覆盖二阶矩输入](issues/M180-issue.md) |
| M173 | Issue  | [[XPU] 单元素选择的常量真分支使编译退出](issues/M173-issue.md) |
| M176 | Issue  | [[XPU] 跨核同步事件编号超限](issues/M176-issue.md) |
| M179 | Issue  | [[XPU] 同核不同引擎缺少统计完成依赖](issues/M179-issue.md) |
| M190 | Issue  | [[XPU] SDNN 不支持同类型 INT64 搬运](issues/M190-issue.md) |

## 新 PR

| 编号 | 类型 | 提交稿 |
|---|---|---|
| M175 | PR  | [[XPU] 保留多结果归约的逐元素尾掩码和零计数](prs/M175-pr.md) |
| D05 | PR  | [[XPU] 限制窄块搬运并在前缀扫描中保留周期性掩码](prs/D05-pr.md) |
| M124 | PR  | [[XPU] 按物理行距读取 Softmax 输入并限制标量写回窗口](prs/M124-pr.md) |
| U06、U29c、M176、M179、M190 | PR  | [[XPU] 匹配 SDNN 位码并统一行缓冲区的布局与同步](prs/sdnn-pr.md) |
| U08a | PR  | [[XPU] 用输出指针追踪在线 Softmax 循环后的行索引](prs/U08a-pr.md) |
| U19 | PR  | [[XPU] 为连续 FP32 激活增加带边界检查的双缓冲路径](prs/U19-pr.md) |
| U20 | PR  | [[LANGUAGE] Center FP32 rows in the LayerNorm forward tutorial](prs/U20-pr.md) |
| U37 | PR  | [[XPU] 显式构造浮点常量时保留负零](prs/U37-pr.md) |
| D03 | PR  | [[BACKEND] Cache XPU callable grids by their resolved dimensions](prs/D03-pr.md) |
| U24 | PR  | [[BACKEND] Accelerate KL3 public FP32 exp2 and fix positive overflow](prs/U24-pr.md) |
| M139 | PR  | [[BACKEND] Keep KL3 scalar erf in FP32 and preserve signed zero](prs/M139-pr.md) |
| U05 | PR  | [[BACKEND] Preserve KL3 FP32 tanh saturation, signed zeros and small inputs](prs/U05-pr.md) |
| F17 | PR  | [[BACKEND] Preserve base-2 semantics for FP32 exp2 on the XPU cluster path](prs/F17-pr.md) |
| U12 | PR  | [[BACKEND] Resolve the SM86 compatibility target on an active KL3 XPU](prs/U12-pr.md) |
| U13 | PR  | [[BACKEND] Lower in-kernel tensor descriptors for XPU TLE DMA](prs/U13-pr.md) |
| U14 | PR  | [[BACKEND] Stage dense BF16 global tiles through descriptor DMA in TLE kernels](prs/U14-pr.md) |
| U27a | PR  | [[BACKEND] Preserve the XPU pipeline buffer address space in GEP lowering](prs/U27a-pr.md) |
| M09 | PR  | [[BACKEND] Bound XPU kernel entry names before ELF conversion](prs/M09-pr.md) |
| U26e | PR  | [[BACKEND] Preserve output columns in ordinary and TLE KL3 reductions](prs/U26e-pr.md) |
| U26b | PR  | [[BACKEND] Preserve masks and fallback values on private-LM loads](prs/U26b-pr.md) |
| U26c | PR  | [[BACKEND] Honor descriptor padding for short cluster GM-to-LM copies](prs/U26c-pr.md) |
| U09 | PR  | [[TEST] Cover both branch orders in sliced XPU Add + LayerNorm](prs/U09-pr.md) |
| U16 | PR  | [[BACKEND] Support indexed local pointers in XPU TLE DSA](prs/U16-pr.md) |
| M168 | PR  | [[XPU] 从原始 IR 重试缓冲预算并守住下限](prs/M168-pr.md) |
| M202、M203 | PR  | [[XPU] 在解释器写回时保留舍入模式与 FP64 精度](prs/M202-pr.md) |
| M198 | PR  | [[XPU] 仅合并掩码和回填语义相同的加载](prs/M198-pr.md) |
| U33、U34、U35、U36 | PR  | [[XPU] 修正 JIT 网格代理的绑定、缓存与钩子](prs/U33-pr.md) |
| M68 | PR  | [[XPU] 按行分派二维短行逐点计算](prs/M68-pr.md) |
| M31、M141、M169、M103、M119、M140、M32、M135 | PR  | [[XPU] 在布局分配和循环切片时同步索引、初值与循环状态](prs/loops-pr.md) |
| M174、M192、M193 | PR  | [[XPU] 补齐低精度数学函数并修正两条 tanh 路径](prs/M174-pr.md) |
| M194 | PR  | [[XPU] 按当前 XPU 目标筛选 TLE raw 链接库](prs/M194-pr.md) |
| M189 | PR  | [[XPU] 补齐 XPU 分析目标的 TableGen 构建依赖](prs/M189-pr.md) |
| M188 | PR  | [[XPU] 安装匹配的 SDNN 目标对象并在配置阶段检查 ABI](prs/M188-pr.md) |
| U39、U44、M171 | PR  | [[XPU] 在类型提升前保留取负符号与等宽张量的位型](prs/words-pr.md) |
| U38 | PR  | [[XPU] 展开主机描述符并同步发射签名](prs/U38-pr.md) |
| U40、U42、M172、M180、M173 | PR  | [[XPU] 保留 BF16 常量位型并规范化 SDNN 的选择与掩码统计](prs/rounding-pr.md) |

## 待核对材料

| 编号 | 类型 | 提交稿 |
|---|---|---|
| M128 | Issue  | [[XPU] 跨列掩码读取错位](review/M128-issue.md) |
| M128、M129、M156 | PR  | [[XPU] 区分全局行距与本地连续槽位，保留每列谓词](review/M128-pr.md) |
| M197 | PR  | [[XPU] 防止短行 FP16 向量化产生零宽张量，保留数值失败用例](review/M197-pr.md) |
| M129 | Issue  | [[XPU] 有填充的投影输入被当成连续搬运](review/M129-issue.md) |
| M156 | Issue  | [[XPU] 转置后保留 47 列时连续拷贝读错](review/M156-issue.md) |
| M158 | Issue  | [[XPU] 掩码平均池化在 128 行分块下出错](review/M158-issue.md) |
| M159 | Issue  | [[XPU] 长序列掩码池化拒绝切片](review/M159-issue.md) |

## 独立厂商提案

| 编号 | 类型 | 提交稿 |
|---|---|---|
| F28 | Issue  | [[XDNN / KL3] FP32 LayerNorm 在高偏置、小方差输入上返回非正方差](vendor/F28-issue.md) |
| F28 | PR  | [[XDNN] 用移位分块 Welford 稳定 FP32 LayerNorm 的均值和方差](vendor/F28-pr.md) |
