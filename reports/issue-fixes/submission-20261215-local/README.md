# FlagTree 本地 Issue 与 PR 对照

[全量筛查](screening.html) · [新增与归并](筛查结论.md) · [筛选与复制](index.html) · [补丁兼容](补丁兼容.md) · [LayerNorm 对照](LayerNorm对照.md) · [其他项目](其他项目跟进.md) · [表格](submission.csv) · [材料校验值](SHA256SUMS)

全量筛查 342 项，正文页收录 74 个主题。共 60 份 Issue 草稿和 40 份不同的 PR 草稿，含 1 组 XDNN 厂商材料，另保留 5 组已开 PR 原帖。

补充草稿按根因分别写 Issue，39 个编号共用 22 份 PR 方案。M175 单列，M158、M159 只补 Issue。F28 交给 XDNN，保留 U20 教程修法。

原 19 项组合包含 5 个已开 PR 和 14 项候选。新增草稿未改变补丁序列。P72 为包含多个修复的累计对照，独立补丁另标。补丁应用检查不代表单独编译或上卡通过。

U14 依赖 U13。F17 沿用 Issue #1248，若已含 #1643，使用兼容增量。D05 组合补丁已含 M175。M124、M128 和 D05 仍待复审。

根据本地快照核对，没有更新 GitHub。P800 结果来自原回执，未重跑整模。不同基线、主机测试和实卡结果分别记录。

## 补充草稿（39）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **M31 · 三维 Softmax 单元素索引形状冲突**<br>[Issue](drafts/M31/issue.md) · [PR](drafts/M31/pr.md) · [原始定位与回执路径](evidence/M31-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `Legalize.cpp`<br>退化维度的单元素范围在广播后保留了错误形状。 | 三维 bias、mask 和 Softmax 的索引相加出现类型冲突。 | 在合法化时等价折叠单元素范围，按目标秩重建索引。 | 带行距、尾块、孔洞的三精度对照各 0/8 → 8/8。与 M141 共用回归。 |
| **M32 · 循环布尔归约无法使用大分块**<br>[Issue](drafts/M32/issue.md) · [PR](drafts/M32/pr.md) · [原始定位与回执路径](evidence/M32-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>循环携带的布尔累加器未随区域内的值一起缩小。 | isinf 与 any 组合在大分块编译失败，被迫回退。 | 同步切分循环状态、条件和退出值，保持原始布尔语义。 | P61 和 N61 每版各 855/855，六个重试用例均保留 2048 分块。 |
| **M68 · 短行逐点核分配了过多列核心**<br>[Issue](drafts/M68/issue.md) · [PR](drafts/M68/pr.md) · [原始定位与回执路径](evidence/M68-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `CoreTiling.cpp`<br>默认按列分配核心时，部分核心超出了短行的逻辑宽度。 | 二维短行逐点核可能越界写入。 | 同宽逐点短行按行分派核心，保留显式设置和其他布局。 | 两套构建各 25/25，前后各 4096 项哨兵完好。 |
| **M103 · Welford 展开后的常量形状不一致**<br>[Issue](drafts/M103/issue.md) · [PR](drafts/M103/pr.md) · [原始定位与回执路径](evidence/M103-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>循环展开缩小使用者后仍复用原宽度的常量。 | 16×32 的 Welford 在编译期类型检查失败。 | 按实际使用片段重建常量，保留原值供未切片的使用者读取。 | 原始 TTIR 可完成降层，双 Welford 三类输入各由 6/8 到 8/8。与 M119、M140 共用回归。 |
| **M119 · Welford 循环跨区域引用无效值**<br>[Issue](drafts/M119/issue.md) · [PR](drafts/M103/pr.md) · [原始定位与回执路径](evidence/M119-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>展开循环后值映射跨越了有效支配范围。 | 32×64 分块在 SSA 校验阶段被拒绝。 | 同步映射循环初值、区域参数和结果，确保定义支配使用点。 | 原始 TTIR 与双 Welford 回归通过。共享用例不重复计入 M103。 |
| **M129 · 有填充的投影输入被当成连续搬运**<br>[Issue](drafts/M129/issue.md) · [PR](drafts/M129/pr.md) · [原始定位与回执路径](evidence/M129-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `LoadStoreOpToLLVM.cpp`<br>仅凭连续提示合并读取，没有核实跨行实际地址。 | 带填充的投影和 RMS 读取可能越过有效地址范围。 | 逐项核对全局和本地地址关系，无法证明连续时按实际地址读。 | 原始 374,784 个包中发现两组越界。通用修正已过设备回归，需与 M156 合查。 |
| **M135 · 二分查找展开后循环状态宽度冲突**<br>[Issue](drafts/M135/issue.md) · [PR](drafts/M32/pr.md) · [原始定位与回执路径](evidence/M135-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>while 内部值已切片，条件和循环参数仍用整宽张量。 | bucketize 无法通过类型检查。 | 统一切分循环参数、条件转交的值和退出结果。 | P61、N61 已复核循环边界。与 M32 共用改动，保留整数二分反例。 |
| **M140 · 连续归约错误复用共享累加器**<br>[Issue](drafts/M140/issue.md) · [PR](drafts/M103/pr.md) · [原始定位与回执路径](evidence/M140-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>同一循环中均值、中心平方和和计数按不同宽度切片。 | 后续 Welford 合并时参数形状不同。 | 按实际使用点同步切分初值、循环状态和合并结果。 | 原 TTIR 与双 Welford 实卡回归通过。与 M103、M119 共用回归。 |
| **M141 · 三维 ExpandDims 保留整宽来源**<br>[Issue](drafts/M141/issue.md) · [PR](drafts/M31/pr.md) · [原始定位与回执路径](evidence/M141-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `UnrollControl.cpp`<br>展开后继续沿用切片前的来源维度和布局。 | 三维索引升维、广播发生形状冲突。 | 按实际插入轴和切片后的形状重建升维与关联布局。 | P20、N15 的三维索引各 24/24 通过。与 M31 共用同一批输入。 |
| **U33 · 预热后关键字调用重复绑定**<br>[Issue](drafts/U33/issue.md) · [PR](drafts/U33/pr.md) · [原始定位与回执路径](evidence/U33-review.json) · [早期发射补丁](references/U33.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [原版用整组增量](compat/U33-group-plain.patch) · [已有 19 项时用整组增量](compat/U33-group-after_19.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `jit.py`<br>显式关键字绕开固定网格的快速入口。 | 相同内核每次调用重复解析参数。 | 只缓存调用入口，每轮重查流、钩子、设备缓存和全局变量。 | 官方对照 72/91，工作区 78/91，修改后各 91/91。热调用仍慢于 eager。 |
| **U34 · 网格代理复用过期的核**<br>[Issue](drafts/U34/issue.md) · [PR](drafts/U33/pr.md) · [原始定位与回执路径](evidence/U34-review.json) · [早期发射补丁](references/U33.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [原版用整组增量](compat/U33-group-plain.patch) · [已有 19 项时用整组增量](compat/U33-group-after_19.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `jit.py`<br>代理私有缓存绕过设备缓存和后加的预钩子。 | 清空缓存或安装钩子后仍执行旧核。 | 去掉私有核表，每次读取当前设备缓存和预钩子。 | 预热后加钩子、清设备缓存、清核表三项由失败转通过。与 U33 共同复验。 |
| **U35 · 预编译回调访问缺失选项**<br>[Issue](drafts/U35/issue.md) · [PR](drafts/U33/pr.md) · [原始定位与回执路径](evidence/U35-review.json) · [早期发射补丁](references/U33.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [原版用整组增量](compat/U33-group-plain.patch) · [已有 19 项时用整组增量](compat/U33-group-after_19.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `jit.py`<br>回调直接读取后端未提供的合作网格字段。 | 首次编译或切换调试参数触发 AttributeError。 | 缺少合作网格选项时按关闭处理，使用真实参数签名。 | 四类签名的回调、返回与序列化检查 12/12 通过。仅主机验证。 |
| **U36 · JIT 常量类型与零符号发生键冲突**<br>[Issue](drafts/U36/issue.md) · [PR](drafts/U33/pr.md) · [原始定位与回执路径](evidence/U36-review.json) · [早期发射补丁](references/U33.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [原版用整组增量](compat/U33-group-plain.patch) · [已有 19 项时用整组增量](compat/U33-group-after_19.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `jit.py`<br>二级查找把相等的不同类型常量及正负零视作同一参数。 | 编译期分支不同的调用会复用错误内核。 | 区分类型和浮点表示，按同一规则编码嵌套常量。 | 整数、布尔、浮点、正负零及嵌套元组的 7 组冲突已回归。与 U33 共用发射代码。 |
| **U38 · 主机描述符直接读写未降层**<br>[Issue](drafts/U38/issue.md) · [PR](drafts/U38/pr.md) · [原始定位与回执路径](evidence/U38-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `描述符降层与 XPU 驱动`<br>宿主描述符未拆成指针和布局参数，驱动实参与内核签名不同步。 | 直接 load、store 及带步幅的边界访问失败。 | 在非 TLE 路径展开描述符，同步生成发射参数和越界填充。 | 直接读写 0/12 → 12/12，边界 35/42 → 42/42。区别于 U13 的核内描述符。 |
| **U37 · 构造标量时丢失负零**<br>[Issue](drafts/U37/issue.md) · [PR](drafts/U37/pr.md) · [原始定位与回执路径](evidence/U37-review.json) · [负零常量补丁](references/U37.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `semantic.py`<br>按数值等于零统一生成正零常量。 | 显式负零的符号在算术前丢失。 | 显式浮点负零走同类型常量构造，保留零符号。 | 两套运行时的位型对照由 2/12 改善至 12/12。 |
| **U39 · 逐元素取负丢失零符号**<br>[Issue](drafts/U39/issue.md) · [PR](drafts/U37/pr.md) · [原始定位与回执路径](evidence/U39-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `semantic.py`<br>用正零减输入，在标量与向量路径得到不同的零符号。 | 改变分块可能改变浮点输出的符号位。 | cluster 用负零减，SDNN 用乘负一，BF16 在 FP32 中运算后回转。 | 官方、工作区的 35 项对照均通过。结论限直接取负。 |
| **U40 · SDNN 填充 BF16 常量失败**<br>[Issue](drafts/U40/issue.md) · [PR](drafts/U40/pr.md) · [原始定位与回执路径](evidence/U40-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `KL3Storage.cpp`<br>将单纯的 BF16 常量写回送入不支持的算术转换。 | 非零值可能中断编译，负零可能变成正零。 | 只对已证明仅填充和搬运的路径保留 16 位载荷。 | P20 与 N15 含尾块和独立运算的三精度写回各 12/12 通过。 |
| **U42 · BF16 字面量被提前截断**<br>[Issue](drafts/U42/issue.md) · [PR](drafts/U40/pr.md) · [原始定位与回执路径](evidence/U42-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `ir.cc`<br>get_bf16 先用六位小数的字符串表示浮点数。 | 1e−9 在转换前变成零，边界值舍入错误。 | 直接用 APFloat 转换，避免十进制文本往返。 | 128、512、1024 分块原错 499、2035、4083 项，修正后均为 0。 |
| **M156 · 转置后保留 47 列时连续拷贝读错**<br>[Issue](drafts/M156/issue.md) · [PR](drafts/M129/pr.md) · [原始定位与回执路径](evidence/M156-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `LoadStoreOpToLLVM.cpp`<br>行距未知且读取包跨行时仍假设地址连续。 | 转置切片复制成功，但元素来自错误位置。 | 行距不明时按各元素实际地址读取，保留可证明的连续路径。 | 原 40 组中 24 组错误，修正后错误为 0。三种精度共 120 组通过。 |
| **U44 · BF16 位重解释前被拓宽**<br>[Issue](drafts/U44/issue.md) · [PR](drafts/U44/pr.md) · [原始定位与回执路径](evidence/U44-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `KL3Elementwise.cpp`<br>将纯载荷链误判为需要提升到 FP32 的算术。 | 16 位重解释失效，零和非有限值的位型可能改变。 | 先检查使用链，对纯位搬运保留 16 位载荷和掩码。 | 两个后端覆盖 BF16 全部位型。导入 arith.bitcast 的编译问题见 M171。 |
| **M168 · 缓冲预算重试复用已降层模块**<br>[Issue](drafts/M168/issue.md) · [PR](drafts/M168/pr.md) · [原始定位与回执路径](evidence/M168-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) · [编译重试与测试](compat/M168.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `compiler.py`<br>文件入口重试时复用上次已改写的模块，折半预算还可能越过下限。 | 合法的较小预算也会编译失败。 | 重试时从原始文本重新解析，预算最低保留 16。 | 官方 Python 对照 3/5 → 5/5，成功结果与直接指定预算一致。 |
| **M169 · 去掉单元素维度后无法推导布局**<br>[Issue](drafts/M169/issue.md) · [PR](drafts/M169/pr.md) · [原始定位与回执路径](evidence/M169-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `TritonToTritonXPUPass.cpp`<br>共享行号或布尔掩码被直接 reshape，原布局仍被另一使用点依赖。 | 二维加载与一维写回并存时编译失败。 | 只在目标使用点重建去掉单维的索引，不改变其他使用者。 | 三套构建各 12/12 个索引反例通过，另含三维三精度实卡对照。 |
| **M171 · 导入的等宽张量位转换被拒绝**<br>[Issue](drafts/M171/issue.md) · [PR](drafts/U44/pr.md) · [原始定位与回执路径](evidence/M171-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `KL3Elementwise.cpp`<br>导入的 arith.bitcast 未进入后端已支持的位转换路径。 | 含 IEEE 乘法补偿的归一化 TTIR 编译失败。 | 同形、同布局、等位宽时规范化为 tt.bitcast。 | 原版 0/6，三种类型的编译对照已过。设备数值仍待复验。 |
| **M172 · SDNN 无法降低掩码单样本 Welford**（含 U29a）<br>[Issue](drafts/M172/issue.md) · [PR](drafts/M172/pr.md) · [原始定位与回执路径](evidence/M172-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRounding.cpp`<br>后端缺少对单位权重三结果归约的等价实现。 | 同一归一化图在 tt.reduce 停止编译。 | 限定布尔掩码和单位权重，分步计算均值、中心平方和与有效计数。 | 三类输入各从 0/4 到 4/4。非单位权重仍拒绝。M175 另处理 cluster 尾块。 |
| **M173 · 单元素选择的常量真分支使编译退出**<br>[Issue](drafts/M173/issue.md) · [PR](drafts/M173/pr.md) · [原始定位与回执路径](evidence/M173-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRounding.cpp`<br>转换阶段翻转单元素比较时未正确处理常量真分支。 | 空计数保护表达式触发编译器异常。 | 仅对可证明等价的分支交换操作数和比较谓词，保留其他使用点。 | P18、N14 三精度离线编译通过，设备数值待复验。 |
| **M174 · KL3 低精度数学函数缺少重载**<br>[Issue](drafts/M174/issue.md) · [PR](drafts/M174/pr.md) · [原始定位与回执路径](evidence/M174-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `libdevice.py`<br>按输入类型分派时找不到 BF16 tanh 和低精度 erf 的入口。 | 同一表达式只有显式升精度后才能编译。 | 缺失的类型先调用 FP32 重载，在原算子处回转一次。 | KL3 编译 26/32 → 32/32。工作区 FP16 erf 与 CPU 舍入仍有差异。 |
| **M176 · 跨核同步事件编号超限**（含 U29b）<br>[Issue](drafts/M176/issue.md) · [PR](drafts/M176/pr.md) · [原始定位与回执路径](evidence/M176-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRowContracts.cpp`<br>分块仿射归一化的事件编号超出可用范围。 | 事件达到 64 时可能写回错误的归一化结果。 | 仅移除可证明冗余的前向等待，保留初始和反馈事件，约束实际事件编号。 | 已测 LLVM 编号不超过 63。尚未覆盖无法证明事件容量的图。 |
| **M179 · 同核不同引擎缺少统计完成依赖**<br>[Issue](drafts/M179/issue.md) · [PR](drafts/M176/pr.md) · [原始定位与回执路径](evidence/M179-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRowContracts.cpp`<br>同一核心的不同引擎发出操作时共用了错误的前驱。 | FP16 掩码行统计重复运行偶发整行错值。 | 按基本块、核心和引擎追踪前驱，为跨引擎依赖保留同步。 | 独立同步回归 6/12 → 12/12，行算子 30/30。与 M176 分开归因。 |
| **M180 · 掩码样本复用时覆盖二阶矩输入**<br>[Issue](drafts/M180/issue.md) · [PR](drafts/M172/pr.md) · [原始定位与回执路径](evidence/M180-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRounding.cpp`<br>末端减法原地覆盖仍供归约读取的共享缓冲。 | 相同掩码下等价的归一化表达式输出不同。 | 只在掩码完全一致且最终链单一使用时替换数据来源。 | P48、N48 各通过 1500 次读法对照和 1200 次块形状复测。 |
| **M188 · 旧 SDNN 依赖对 INT32 复制执行转换**<br>[Issue](drafts/M188/issue.md) · [PR](drafts/M188/pr.md) · [原始定位与回执路径](evidence/M188-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `xpu.py · CMakeLists.txt`<br>旧对象包将等宽 INT32 搬运编码成带转换的 DMA。 | 复制后第一次整数加法即出现错值。 | 对齐安装、ABI 检查与构建清单，使用配套的 0.3.6.9.2 对象和位码。 | P60、N60 的一维 INT32 复制与加法各 12/12，另有混合整数对照。 |
| **M189 · XPU 分析目标缺少生成步骤依赖**<br>[Issue](drafts/M189/issue.md) · [PR](drafts/M189/pr.md) · [原始定位与回执路径](evidence/M189-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `CMakeLists.txt`<br>TritonXPUAnalysis 没有显式依赖 TritonTableGen。 | 冷构建时可能先编译再生成所需头文件。 | 声明目标依赖，保证生成步骤先于分析目标。 | 重跑补齐 12 个生成步骤，目标对象与实测版本哈希一致。 |
| **M190 · SDNN 不支持同类型 INT64 搬运**<br>[Issue](drafts/M190/issue.md) · [PR](drafts/M188/pr.md) · [原始定位与回执路径](evidence/M190-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNNRowContracts.cpp`<br>64 位整数未被映射到可用的传输宽度。 | 整数复制和加法在生成 LLVM 时失败。 | 调度后按两个 32 位字搬运，换算长度、偏移和步长，保留原字节数。 | 一维、二维、混合与偏移各 12 组通过。未覆盖任意布局或 FP64。 |
| **M192 · FP16 标量 tanh 触发地址未对齐**<br>[Issue](drafts/M192/issue.md) · [PR](drafts/M174/pr.md) · [原始定位与回执路径](evidence/M192-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `libdevice.py`<br>KL3 原生 htanh 的隐式转换路径触发设备错误 716。 | 半精度 tanh 调用失败。 | 显式扩为 FP32，调用修正后的 tanhf，再在算子边界回转。 | P68、N68 各 32/32 通过。底层 SDK 的 htanh 入口仍未替换。 |
| **M193 · hvtanh 两个半向量误用余弦**<br>[Issue](drafts/M193/issue.md) · [PR](drafts/M174/pr.md) · [原始定位与回执路径](evidence/M193-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `trigonometric.xpu`<br>向量函数把两半输入都传给余弦计算。 | 直接调用 hvtanh 返回错误的激活值。 | 两个半向量都调用 vtanhf，保留原合并顺序。 | 两版直接调用覆盖全部 65,536 个 FP16 位型，按既有容差与特殊值规则通过。 |
| **M194 · TLE raw 晚链接混入两套目标库**<br>[Issue](drafts/M194/issue.md) · [PR](drafts/M194/pr.md) · [原始定位与回执路径](evidence/M194-review.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `compiler.py`<br>晚链接时同时引入 Bigcore 和 SDNN 的设备库。 | 不属于当前目标的符号进入最终链接。 | 按当前目标筛选设备库，早期和晚期链接保持同一目标。 | 双版本三精度设备回归通过。保留可选库和其他链接入口。 |
| **M197 · 短行 FP16 向量化产生零宽张量**<br>[Issue](drafts/M197/issue.md) · [PR](drafts/M197/pr.md) · [原始定位与回执路径](evidence/M197-review.json) · [独立源码补丁](references/M197.patch) · [短行与缓存测试](references/row-tests.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `TileAnalysis.cpp`<br>把多行元素总数当作单行可用宽度。 | 3840×15 掩码 Softmax 生成 128×0 向量，无法编译。 | 按最后一维核实完整向量，并保留每核计数检查。 | N69 的 26/30 恢复至 N70、N71、P72 各 30/30。新设备数值仍待验。 |
| **M198 · 同址加载合并使旋转后的 K 全零**<br>[Issue](drafts/M198/issue.md) · [PR](drafts/M198/pr.md) · [原始定位与回执路径](evidence/M198-review.json) · [独立源码补丁](references/M198.patch) · [短行与缓存测试](references/row-tests.patch) · [P72 累计对照（含其他改动）](references/P72.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `MemoryCache.cpp`<br>仅凭相同地址复用不同谓词和回填值的读取。 | Nomic 的 FP16 旋转位置编码错误复用了先前的结果。 | 核对掩码、回填、类型和搬运属性，只在中间无写入冲突时复用。 | 每版 78 项 pass 测试和 9 个原算子重编对照。其余存储偏差和整模另验。 |
| **M202 · 解释器忽略显式向零舍入**<br>[Issue](drafts/M202/issue.md) · [PR](drafts/M202/pr.md) · [原始定位与回执路径](evidence/M202-review.json) · [解释器联合补丁](references/M202.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `interpreter.py`<br>窄化时使用 NumPy 默认舍入，没有执行显式 RTZ。 | 处于相邻表示值之间的输入被写成远离零的结果。 | 只把绝对值增大的结果向零修正一档，分别处理溢出和非有限值。 | 两套主机环境各 21 项通过。与 M203 共用解释器回归。 |
| **M203 · FP64 写回 BF16 时发生二次舍入**<br>[Issue](drafts/M203/issue.md) · [PR](drafts/M202/pr.md) · [原始定位与回执路径](evidence/M203-review.json) · [解释器联合补丁](references/M202.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `interpreter.py`<br>普通写回路径先把 FP64 转成 FP32，再编码为 BF16。 | 跨越舍入中点，261,116 个样本中有 65,278 项不同。 | 从原 FP64 值直接生成目标格式，保留相对中点的位置。 | 已覆盖 BF16 正负相邻值中点、两侧邻居和溢出。与 M202 共享测试。 |

- **M31**　M31、M141 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M32**　M32、M135 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M68**　累计补丁只作定位，提交前需拆分并核对依赖。
- **M103**　M103、M119、M140 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M119**　M103、M119、M140 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M129**　M129、M156 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M135**　M32、M135 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M140**　M103、M119、M140 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M141**　M31、M141 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **U33**　U33、U34、U35、U36 共用一份 PR 草稿。已按原版和 19 项组合分别整理增量。缓存键函数 24 组主机检查通过，完整 JIT、驱动和设备需在新组合上复验。
- **U34**　U33、U34、U35、U36 共用一份 PR 草稿。已按原版和 19 项组合分别整理增量。缓存键函数 24 组主机检查通过，完整 JIT、驱动和设备需在新组合上复验。
- **U35**　U33、U34、U35、U36 共用一份 PR 草稿。已按原版和 19 项组合分别整理增量。缓存键函数 24 组主机检查通过，完整 JIT、驱动和设备需在新组合上复验。
- **U36**　U33、U34、U35、U36 共用一份 PR 草稿。已按原版和 19 项组合分别整理增量。缓存键函数 24 组主机检查通过，完整 JIT、驱动和设备需在新组合上复验。
- **U38**　累计补丁只作定位，提交前需拆分并核对依赖。
- **U37**　U37、U39 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **U39**　U37、U39 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。 已开 #1652 包含部分 SDNN 取负逻辑，先核对尚缺的位型路径。
- **U40**　U40、U42 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **U42**　U40、U42 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M156**　M129、M156 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **U44**　U44、M171 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M168**　已分离 IR 重试及下限保护，含测试。原版和 19 项组合均验证补丁应用，独立编译待验。
- **M169**　累计补丁只作定位，提交前需拆分并核对依赖。
- **M171**　U44、M171 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M172**　M172、M180 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M173**　累计补丁只作定位，提交前需拆分并核对依赖。
- **M174**　M174、M192、M193 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M176**　M176、M179 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M179**　M176、M179 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M180**　M172、M180 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M188**　M188、M190 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M189**　累计补丁只作定位，提交前需拆分并核对依赖。
- **M190**　M188、M190 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M192**　M174、M192、M193 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M193**　M174、M192、M193 共用一份 PR 草稿。累计补丁只作定位，提交前需拆分并核对依赖。
- **M194**　累计补丁只作定位，提交前需拆分并核对依赖。
- **M197**　该组有独立补丁。
- **M198**　该组有独立补丁。
- **M202**　M202、M203 共用一份 PR 草稿。该组有独立补丁。
- **M203**　M202、M203 共用一份 PR 草稿。该组有独立补丁。

## 本地 PR 草稿（17）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **F17 · exp2 的底数错误**<br>[PR](drafts/F17/pr.md) · [补丁](drafts/F17/changes.patch) · [已有 #1643 时使用](variants/F17-after-1643.patch) · [复现包](drafts/F17/F17-repro.zip) · [复测依据](evidence/official.json) · [Issue #1248](https://github.com/flagos-ai/FlagTree/issues/1248) | `LegalizeExternEW.cpp`<br>cluster 路径把 FP32 的 exp2 编译成自然指数。 | 输入 3 得到 20.085537，正确值是 8。 | 改为 exp(x × ln 2)，保留以 2 为底的语义。 | 块长 256 和 8192 均通过。仅处理 #1248 的底数错误。 |
| **U05 · tanh 饱和与负零**<br>[Issue](drafts/U05/issue.md) · [PR](drafts/U05/pr.md) · [补丁](drafts/U05/changes.patch) · [复现包](drafts/U05/U05-repro.zip) · [复测依据](evidence/official.json) | `trigonometric.xpu`<br>指数商在饱和区溢出，在零附近相减又损失精度。 | 大输入可能返回 NaN，极小值和负零可能丢失。 | 饱和时返回带符号的 1，极小值原样返回，小幅向量使用五次奇多项式。 | 普通与 TLE 的标量、向量用例 0/4 → 4/4。 |
| **U09 · 分支互换缺少回归**<br>[PR](drafts/U09/pr.md) · [补丁](drafts/U09/changes.patch) · [复现包](drafts/U09/U09-repro.zip) · [复测依据](evidence/supplement.json) · [PR #1797](https://github.com/flagos-ai/FlagTree/pull/1797) | `scf.if · 测试覆盖`<br>切片后的两条分支曾生成不同布局。#1797 已修复，但缺少交换分支后的全网格测试。 | 若问题复发，Add + LayerNorm 可能在合流时编译失败或写错结果。 | 对 3 份 TTIR 交换分支并反转条件，逐项核对输出和保护区。 | 两轮均通过原始 3/3、交换 3/3。只补测试。 |
| **U12 · SM86 兼容入口**<br>[Issue](drafts/U12/issue.md) · [PR](drafts/U12/pr.md) · [补丁](drafts/U12/changes.patch) · [复现包](drafts/U12/U12-repro.zip) · [复测依据](evidence/official.json) | `compiler.py`<br>P800 后端把 SM86 兼容参数当作真实 XPU 架构号。 | LLVM 找不到 xpu86，内核无法编译。 | 确认当前设备是 KL3 后，采用驱动返回的目标。 | 两种入口均解析为 KL3，求和均为 561。 |
| **U13 · 核内 BF16 描述符**<br>[Issue](drafts/U13/issue.md) · [PR](drafts/U13/pr.md) · [补丁](drafts/U13/changes.patch) · [复现包](drafts/U13/U13-repro.zip) · [复测依据](evidence/official.json) | `LoadStoreOpToLLVM.cpp`<br>XPU 转 LLVM 时漏掉了内核创建的张量描述符。 | 带行距和列偏移的 BF16 复制无法编译。 | 转换描述符基址，让 DMA 保留范围、行距和偏移。 | 原版编译失败。修订版 15 × 128 项均正确，区域外哨兵未改变。 |
| **U14 · TLE 读写 BF16 指针**<br>[Issue](drafts/U14/issue.md) · [PR](drafts/U14/pr.md) · [叠加 U13 的补丁](drafts/U14/after-U13.patch) · [复现包](drafts/U14/U14-repro.zip) · [复测依据](evidence/official.json) | `TritonToTritonXPUPass.cpp`<br>TLE 将寄存器提升到 FP32，普通全局指针仍要求 BF16。 | Bias + GELU 读写时无法通过类型检查。 | 先应用 U13，再用描述符 DMA 暂存满足对齐条件的连续二维块。 | 两种形状的读写 2/8 → 8/8，另有 11 项编译检查通过。 |
| **U16 · DSA 本地指针缺失**<br>[PR](drafts/U16/pr.md) · [补丁](drafts/U16/changes.patch) · [复现包](drafts/U16/U16-repro.zip) · [复测依据](evidence/supplement.json) · [Issue #1111](https://github.com/flagos-ai/FlagTree/issues/1111) | `tle_supported.py`<br>XPU 的 tle.dsa 未导出 local 和 local_ptr。 | 指定 scope=tle.dsa.local 的内核无法编译。 | 复用 XPU 的 GPU 本地分配和索引接口，拒绝把 SDNN 缓冲区当作指针。 | 独立回归 19/42 → 42/42。含 23 项主机检查和 19 项设备读写。 |
| **U20 · LayerNorm 高偏置误差**<br>[Issue](drafts/U20/issue.md) · [PR](drafts/U20/pr.md) · [补丁](drafts/U20/changes.patch) · [复现包](drafts/U20/U20-repro.zip) · [复测依据](evidence/official.json) · [LayerNorm 方案对照](LayerNorm对照.md) | `05-layer-norm.py`<br>教程前向直接累加带大偏置的 FP32 输入。 | 均值误差传入方差，归一化结果超差。 | 每行先减去首元素，再算均值和方差。保存均值时加回偏移。 | 恒等仿射的 524,288 项相对 CPU FP64 超差 191 → 0。随机仿射两版均为 0。 |
| **U24 · FP32 exp2 溢出与耗时**<br>[Issue](drafts/U24/issue.md) · [PR](drafts/U24/pr.md) · [补丁](drafts/U24/changes.patch) · [复现包](drafts/U24/U24-repro.zip) · [复测依据](evidence/official.json) | `trigonometric.xpu`<br>公开设备函数在常用区间走软件双精度路径，正溢出分支返回零。 | 正溢出结果错误，调用该函数的 SiLU 也变慢。 | 常用区间用 FP32 多项式，边界继续查表，正溢出返回正无穷。 | 589,848 个输入的分类错误 9,218 → 0。419 万元素 SiLU 中位耗时 15.573 → 0.794 ms。 |
| **U26b · 掩码读取的布局错位**<br>[Issue](drafts/U26b/issue.md) · [PR](drafts/U26b/pr.md) · [补丁](drafts/U26b/changes.patch) · [复现包](drafts/U26b/U26b-repro.zip) · [复测依据](evidence/official.json) | `TLECoreTiling.cpp`<br>本地指针变换布局时，掩码和回填值仍保留旧布局。 | 编译可能失败，或在无效位置返回错误值。 | 随指针同步转换掩码和回填值，逐元素保留条件选择。 | 掩码读取 0/13 → 13/13，原例 8 种配置均无错行。 |
| **U26c · 短 DMA 尾部未填充**<br>[Issue](drafts/U26c/issue.md) · [PR](drafts/U26c/pr.md) · [补丁](drafts/U26c/changes.patch) · [复现包](drafts/U26c/U26c-repro.zip) · [复测依据](evidence/official.json) | `LoadStoreOpToLLVM.cpp`<br>短 DMA 只写有效前缀，忽略描述符指定的填充值。 | FP16 和 BF16 行和可能混入上轮残留值。 | 等搬运完成后，按描述符用零或 NaN 补齐尾部。 | 两种精度的错行各从 600 降至 0。回归 7/29 → 29/29。 |
| **U26e · 逐列归约丢失输出列**（含 U26f、U26g）<br>[Issue](drafts/U26e/issue.md) · [PR](drafts/U26e/pr.md) · [补丁](drafts/U26e/changes.patch) · [复现包](drafts/U26e/U26e-repro.zip) · [复测依据](evidence/official.json) | `TileAnalysis.cpp`<br>沿轴 0 归约时，编译器连同输出列一起折叠。 | 8 × 1024 输入的 1024 个列和被压到 128 个槽，布局校验失败。 | 只折叠归约轴，按每核实际槽数分配缓存，并对齐搬运与索引布局。 | 普通归约 6/48 → 48/48。含 TLE 和缓存检查共 144/144。 |
| **U27a · 三级流水的地址空间**<br>[Issue](drafts/U27a/issue.md) · [PR](drafts/U27a/pr.md) · [补丁](drafts/U27a/changes.patch) · [复现包](drafts/U27a/U27a-repro.zip) · [复测依据](evidence/official.json) | `LoadStoreOpToLLVM.cpp`<br>生成标量地址时丢失了当前流水缓冲区的地址空间。 | 每核 32 字节、三级流水的 FP32 归约编译失败。 | 计算地址时沿用当前轮转缓冲区的 LLVM 指针类型。 | 配置通过数 5/6 → 6/6，每种配置的 64 个行和均正确。 |
| **D03 · 等价网格重复编译**<br>[Issue](drafts/D03/issue.md) · [PR](drafts/D03/pr.md) · [补丁](drafts/D03/changes.patch) · [复现包](drafts/D03/D03-repro.zip) · [复测依据](evidence/official.json) | `jit.py`<br>JIT 在求值前用 grid 回调对象作为缓存键。 | 新回调即使返回同一网格，也会触发重复编译。 | 绑定参数后只求值一次，按实际网格维度缓存和发射。 | 预热 8 次，缓存项从 5 个降到 1 个。回归 0/6 → 6/6。 |
| **M09 · 内核名过长**<br>[Issue](drafts/M09/issue.md) · [PR](drafts/M09/pr.md) · [补丁](drafts/M09/changes.patch) · [复现包](drafts/M09/M09-repro.zip) · [复测依据](evidence/official.json) | `compiler.py · triton_xpu.cc`<br>编译缓存和 ELF 转换直接以完整内核名命名文件。 | 文件名超过系统长度限制，编译或发射失败。 | 超长符号使用短前缀与 SHA-256 摘要，在元数据中保留原名。 | 编译与发射 1/3 → 3/3，每个内核的 128 个输出均正确。 |
| **M139 · 标量 erf 的负零与耗时**<br>[Issue](drafts/M139/issue.md) · [PR](drafts/M139/pr.md) · [补丁](drafts/M139/changes.patch) · [复现包](drafts/M139/M139-repro.zip) · [复测依据](evidence/official.json) | `trigonometric.xpu`<br>倒数表达式的双精度常量触发软件除法，零输入没有单独处理。 | 运行变慢，负零变成正零。 | 改用 FP32 常量，零输入保留原位型。 | 中位耗时 319.79 → 278.54 µs。最大绝对误差从 3.03×10⁻⁷ 增至 4.49×10⁻⁷，仍低于 6×10⁻⁷。 |
| **M175 · 尾块 Welford 多计空核**<br>[Issue](drafts/M175/issue.md) · [PR](drafts/M175/pr.md) · [独立补丁](drafts/M175/changes.patch) · [复现包](drafts/M175/M175-repro.zip) · [原版与两组对照](evidence/M175.json) · [D05 配套补丁](hold/D05/Rscan-M175.patch) · [归约原始汇总](hold/D05/summary.json) · [两套补丁顺序与验证范围](补丁兼容.md) | `Mask.cpp · 多结果归约`<br>按首个元素决定整段是否执行，跳过了空核应参与的归约合并。 | 有效宽度 257 被计为 258，均值、方差和归一化输出随之偏移。 | 保留归约维度的逐元素掩码和空核零计数，继续保护无效行。 | 在 Rscan 上只加 M175，切片 0/18 → 18/18，跨精度 12/24 → 24/24，计数错误 759 → 0。 |

- **F17**　沿用 #1248，解包错误另查。已有 #1643 时只选兼容补丁。
- **U09**　作为 #1797 的回归测试，不更改编译器。
- **U13**　U14 使用此补丁引入的描述符转换。
- **U14**　依赖 U13，不能单独应用。
- **U16**　#1111 讨论 Ascend，仅作关联。本补丁只修改 XPU。
- **U20**　限教程前向。F28 是 XDNN 原生路径的分块 Welford 方案，两者没有同条件设备计时。
- **U24**　公开设备库的 exp2 与 F17 的 cluster 编译路径分开验证。最大有限误差为 1 ULP。
- **U26c**　仅覆盖主机描述符的零或 NaN 尾部填充。
- **U26e**　合并 U26f、U26g 的测试范围。嵌套 Welford 另查。
- **M09**　与 #1643 同改 triton_xpu.cc，组合验证时先应用 #1643。
- **M175**　原版与仅 Rscan 的归约输出、计数逐位一致。实卡通过的是 Rscan 与 M175 组合。独立补丁已核对应用，未单独上卡。D05 组合包已含该改动。

## 仅 Issue（6）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **U06 · 多行 LayerNorm 取错分母**<br>[Issue](drafts/U06/issue.md) · [复现包](drafts/U06/U06-repro.zip) · [复测依据](evidence/official.json) · [LayerNorm 方案对照](LayerNorm对照.md) · [P72 累计对照（含其他改动）](references/P72.patch) | `SDNN 行缓冲`<br>归约结果紧密存放，下游却按固定行距取数。 | 多行仿射归一化可能误用首行分母。 | 建议统一读写行距，逐行读取分母，再验证单行和乘倒数变体。 | 原版最大绝对误差为 SDNN 11.80043、cluster 1.91×10⁻⁶。组合版仍有错值。 |
| **U08a · 在线 Softmax 布局冲突**<br>[Issue](drafts/U08a/issue.md) · [复现包](drafts/U08a/U08a-repro.zip) · [复测依据](evidence/official.json) · [独立索引补丁](references/U08a.diff) · [两套补丁顺序与验证范围](补丁兼容.md) | `CoreTiling · tt.addptr`<br>循环结果丢失行索引来源，指针与偏移布局不同。 | 编译在 tt.addptr 的布局检查处中止。 | 建议从输出指针追踪行索引。暂可将循环状态保留为二维。 | 原始 IR 在两版均失败，二维分母对照均无超差。 |
| **U19 · 独立 sigmoid 慢于 eager**<br>[Issue](drafts/U19/issue.md) · [复现包](drafts/U19/U19-repro.zip) · [复测依据](evidence/official.json) · [连续输入优化](references/U19.patch) · [已有 19 项时使用](compat/U19-after_19.patch) · [两套补丁顺序与验证范围](补丁兼容.md) | `JIT 发射与设备搬运`<br>当前计时同时包含 JIT 调用和执行，尚未分离主要开销。 | 419 万个 FP32 输出一致，但两版耗时均高于同轮 eager。 | 建议分开测量发射与内核耗时，再评估连续输入的双缓冲预取。 | 原版 101.38 对 66.60 µs，组合版 111.21 对 71.30 µs。 |
| **U29c · 归一化链接失败与错值**（含 U10）<br>[Issue](drafts/U29c/issue.md) · [复现包](drafts/U29c/U29c-repro.zip) · [复测依据](evidence/official.json) · [P72 累计对照（含其他改动）](references/P72.patch) | `设备库 · SDNN 广播`<br>设备库缺少匹配的 math_rsqrt，逐行标量另有布局偏差。 | 原式无法链接，改写成 1/sqrt 后仍有数值错误。 | 建议先链接匹配的设备库，再分别修正行缓冲布局和逐行广播。 | 两版均缺符号。原版改写后超差 456,251 项，cluster 原式为 0。 |
| **M158 · 掩码平均池化在 128 行分块下出错**<br>[Issue](drafts/M158/issue.md) · [原始定位与回执路径](evidence/M158-review.json) | `KL3 · 双归约`<br>非整块序列下，128 行的掩码双归约与参考不一致，底层原因待查。 | FP32 掩码池化可能无报错返回错值。 | F06 对已验证的 384 列输入选择 32 行分块，保留原 128 行反例。 | 小分块只作为绕行。两次求和的结果验证不代表 128 行原核修复。 |
| **M159 · 长序列掩码池化拒绝切片**<br>[Issue](drafts/M159/issue.md) · [原始定位与回执路径](evidence/M159-review.json) | `UnrollControl.cpp`<br>双归约遇到长序列和末维零步长的掩码，展开阶段拒绝切片。 | 原融合核不能生成可执行程序。 | 对已匹配的长序列改用两个独立求和，保留原融合核复现。 | F06 备选路径已有输出对照。原始展开失败仍需单独修复。 |

- **U06**　P47 与 N47 已过 36 组仿射和 34 组宽度。4 组 2048 列 BF16 仍偏离 FP32 参考，累计补丁待拆分。
- **U08a**　独立索引补丁在 c85deb785 已过原 IR 和两轮 4、8、16 行回归。当前基线仅复核补丁应用。
- **U19**　连续输入优化在 c85deb785 的含 JIT 耗时从 91.212 降至 65.486 µs，仍高于同轮 eager 的 60.146 µs。19 项组合另有兼容增量，仅验补丁应用和语法。
- **U29c**　P22、N17 同时修正设备库和逐行广播后各过 19/19。两者均为累计构建。
- **M158**　保留原核失败记录。绕行结果仅适用于已测配置。
- **M159**　保留原核失败记录。绕行结果仅适用于已测配置。

## 已开 PR（5）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **F21 · 一维读取丢失取模**（含 M181）<br>[Issue](published/F21/issue.md) · [PR](published/F21/pr.md) · [历史原帖回执](evidence/previous-edit-confirm.json) · [已发补丁](published/F21.patch) · [复测依据](evidence/official.json) · [Issue #1458](https://github.com/flagos-ai/FlagTree/issues/1458) · [PR #1465](https://github.com/flagos-ai/FlagTree/pull/1465) | `compiler.py · Rank1Wrap.cpp`<br>SDNN 转换丢失取模，跨行升精度还可能漏读。 | 周期 17 时，第 18、19 项读入填充值，内核仍正常返回。 | 转换前记录周期，按周期边界分段搬运。跨行时同步推进源和目标偏移。 | 周期 7、17、32 的错误项从 12、2、0 全部降至 0。231 项回归通过。 |
| **F22 · 广播常量折叠断言**<br>[Issue](published/F22/issue.md) · [PR](published/F22/pr.md) · [历史原帖回执](evidence/previous-edit-confirm.json) · [已发补丁](published/F22.patch) · [复测依据](evidence/official.json) · [Issue #1640](https://github.com/flagos-ai/FlagTree/issues/1640) · [PR #1641](https://github.com/flagos-ai/FlagTree/pull/1641) | `Ops.cpp · BroadcastOp::fold`<br>折叠前未核对源常量和目标元素类型。 | f32 常量广播到向量时触发 resizeSplat 断言，在线 Softmax 编译中止。 | 只折叠元素类型相同的常量，否则保留广播操作。 | 原始和缩减 IR 均从触发断言变为分配后验证通过。 |
| **F24 · BF16 舍入与 NaN**（含 U43、M170）<br>[Issue](published/F24/issue.md) · [PR](published/F24/pr.md) · [历史原帖回执](evidence/previous-edit-confirm.json) · [已发补丁](published/F24.patch) · [复测依据](evidence/official.json) · [Issue #1642](https://github.com/flagos-ai/FlagTree/issues/1642) · [PR #1643](https://github.com/flagos-ai/FlagTree/pull/1643) | `LoadStoreOpToLLVM.cpp`<br>默认路径用丢弃位判断中点，快速写回可能丢失 NaN 尾数。 | 中点舍入方向错误，NaN 变成无穷后会漏过 isnan 检查。 | 以保留的第 16 位就近取偶，单独处理 NaN，保留共享计算的舍入点。 | 写回 1/9 → 9/9。含共享计算共 59 项回归通过。 |
| **U07 · SiLU 查表失败**（含 U25）<br>[Issue](published/U07/issue.md) · [PR](published/U07/pr.md) · [历史原帖回执](evidence/previous-edit-confirm.json) · [已发补丁](published/U07.patch) · [复测依据](evidence/official.json) · [Issue #1651](https://github.com/flagos-ai/FlagTree/issues/1651) · [PR #1652](https://github.com/flagos-ai/FlagTree/pull/1652) | `compiler.py · make_ewtable`<br>SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。 | 首次编译报 KeyError，宽区间查表外推还会增大误差。 | 注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。 | 用例 0/2 → 2/2。在 [−3, 3] 的 65,536 个输入上最大绝对误差 1.967×10⁻⁵。 |
| **N01 · 向量指数逐通道取数**（含 N02）<br>[Issue](published/N01/issue.md) · [PR](published/N01/pr.md) · [历史原帖回执](evidence/previous-edit-confirm.json) · [已发补丁](published/N01.patch) · [复测依据](evidence/official.json) · [Issue #1645](https://github.com/flagos-ai/FlagTree/issues/1645) · [PR #1646](https://github.com/flagos-ai/FlagTree/pull/1646) | `KL3GroupedExp.cpp`<br>KL3 逐个提取 16 个 FP32 通道，再拼回向量。 | 2048 × 2048 Add + Softmax 含 1,138 条提取指令，增加数据搬运。 | 经核私有内存成组搬运，保留逐元素指数运算。 | 提取指令降至 2 条。图回放中位耗时 187.23 → 114.29 µs，仍慢于同轮 eager 的 77.29 µs。 |

- **F21**　厂商更新预编译包后仍需复核。
- **F22**　只验证编译器和 IR，不涉及设备数值。
- **U07**　上表用本地组合的短区间结果。已开 PR 另有宽区间检查。
- **N01**　这里使用 c4133920e 的组合复测。早期 6380a8882 的独立修订为 186.64 → 115.66 µs，同轮 eager 77.34 µs，两个批次分别统计。

## 待复核（3）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **D05 · 窄块多写与尾块归约计数错误**（含 M177）<br>[M175 独立 Issue](drafts/M175/issue.md) · [M175 独立 PR](drafts/M175/pr.md) · [D05 + M175 组合补丁](hold/D05/Rscan-M175.patch) · [已有 Rscan 时只加此增量](hold/D05/M175-after-Rscan.patch) · [M175 归约与扩展集对照](evidence/D05-M175.json) · [Rscan 单补丁对照](hold/D05/Rscan.patch) · [单补丁与归约对照回执](hold/D05/summary.json) · [扩展测试](hold/D05/D05-tests.zip) · [P72 与三项补丁复测](evidence/D05-joint.json) · [Issue #1962](https://github.com/flagos-ai/FlagTree/issues/1962) · [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) | `LoadStoreOpToLLVM.cpp · Legalize.cpp · Mask.cpp`<br>窄块搬运缺少列边界检查。尾块按首个元素跳过整段归约，空核被计入样本。 | 8 × 8 块右侧多写 192 项。归约计数偏大，均值和方差随之偏移。 | D05 的 Rscan 限制搬运行列并传递扫描前缀。配套 M175 保留逐元素掩码和无效行保护。 | Rscan 使额外写入 192 → 0。叠加 M175 后，切片 0/18 → 18/18，跨精度 12/24 → 24/24，计数错误 759 → 0。 |
| **M124 · 多行 Softmax 写回越界**<br>[Issue 初审旧稿（仅追溯）](hold/M124/early-Issue.md) · [PR 初审旧稿（仅追溯）](hold/M124/early-PR.md) · [R124 待复核补丁](hold/M124/R124.patch) · [独立复测回执](hold/M124/summary.json) · [已有 #1643 时使用](hold/M124/R124-after-1643.patch) · [PR #1643](https://github.com/flagos-ai/FlagTree/pull/1643) | `LoadStoreOpToLLVM.cpp`<br>标量写回把同一行的两列当作两行，带填充的指针还误用有效列数定位行首。 | 原版的 128 字节本地缓冲区有 16/32 次写入越界，带偏置时也可能读错行。 | R124 按实际列窗口推进写回，按物理行宽找行首。已含 #1643 时改用兼容补丁。 | 两个版本各通过离线 6/6、行距 8/8、Jina 算子 6/6。原故障镜像未上卡。 |
| **M128 · 跨列掩码读取错位**（含 U26d）<br>[Issue 初审旧稿（仅追溯）](hold/M128/early-Issue.md) · [PR 初审旧稿（仅追溯）](hold/M128/early-PR.md) · [R128 待复核补丁](hold/M128/R128.patch) · [独立复测回执](hold/M128/summary.json) · [PR #1720](https://github.com/flagos-ai/FlagTree/pull/1720) · [PR #1954](https://github.com/flagos-ai/FlagTree/pull/1954) | `LoadStoreOpToLLVM.cpp`<br>全局跨列数据已紧密写入本地，读取却再次乘全局步幅。假谓词也可能触发搬运。 | 读取错误槽位，无效位置覆盖原有回填值。 | R128 保留全局步幅，本地按连续槽读取，搬运前逐项检查掩码。 | R128 在 P800 通过 221/221。上游补丁只做离线对照，仍需核对 #1720 和 #1954 的覆盖范围。 |

- **D05**　已有 Rscan 时只加 M175 增量。两项组合未单跑 28 项扩展集。同一套测试在本地累计版 N33 通过 28/28，Rscan 单独为 16/28，含 M175 的 P72 加 R124、R128、Rscan 为 26/28，仍有两项 axis=1 带孔扫描失败。
- **M124**　使用归档 TTIR 与合成输入。结果限算子，不能推断整模或硬件故障已解决。
- **M128**　原记录中的候选恢复缺少 cluster 参数已单独处理。这里评审 U26d 关联的跨列读取。R128 沿用设备回执，基线和上游实现未做同套实卡对照。

## 厂商草稿（1）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **F28 · 原生 FP32 LayerNorm 方差相消**<br>[Issue](drafts/F28/issue.md) · [PR](drafts/F28/pr.md) · [厂商复现包与参考内核](drafts/F28/P800-LayerNorm.zip) · [同输入复算](evidence/F28.json) · [F06 与厂商前向对照](LayerNorm对照.md) · [F06 历史差分（已在本地）](references/F06-v4.diff) | `XDNN · layer_norm_fwd<float,float>`<br>高偏置、小方差时，平方均值减去均值平方会丢失有效位。 | 原生路径 8 组原输入共 576,865 个输出超差，部分行方差非正。 | 先减行首值，再用分块 Welford 合并均值和中心平方和，批量写回统计量。 | P800 独立原型 40/40 通过。相对原生三输出图，832 列耗时降低 21.14%，768 列增加 7.28%。 |

- **F28**　独立 SDK 原型仅测连续 FP32、列宽 64 至 1536 且为 64 的倍数、ε 为 1e−5。F06 行融合已有分块 Welford。厂商原库仍待修复。

## 不新提（3）

| 编号与材料 | 错误定位 | 错误后果 | 处理办法 | 验证结果 |
|---|---|---|---|---|
| **F20 · 资源耗尽误报**<br>[复测依据](evidence/official.json) · [PR #1709](https://github.com/flagos-ai/FlagTree/pull/1709) | `XPU 编译诊断`<br>历史版本将多类布局错误统一报告为片上内存不足。 | 掩盖实际的 tt.store 类型错误。 | 沿用已合并的 #1709，保留底层错误信息。 | 两版各有 3 份 IR 通过，另 1 份准确报告类型错误。 |
| **N04 · 链接器缺失误判**<br>[历史依据](evidence/history.json) | `LLVM 19 打包`<br>静态文件清单没有反映构建时收集的文件。 | 误判 wheel 缺少链接器，产生多余的打包改动。 | 直接检查最终 wheel 内容，撤回冗余补丁。 | 历史记录 4/4 均含链接器。本轮未重新打包。 |
| **M58 · 周期掩码搬运开销**<br>[复测依据](evidence/official.json) | `注意力 DMA`<br>掩码跨逻辑行时可能退化为逐元素搬运。 | 额外传输可能拖慢内核，当前没有同版计时证据。 | 只对可证明连续的区间分段搬运，补充同版隔离计时后再判断。 | 两版设备程序均为 8,728 字节且内容相同。性能收益待测。 |

