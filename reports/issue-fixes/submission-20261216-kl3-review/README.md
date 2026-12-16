# FlagTree · P800 KL3 问题、修复与验证

[离线浏览和复制](index.html) · [PR 与问题对应表](issue-links.csv) · [原 110 份稿件](screening.csv) · [复现命令](reproduction.md) · [补丁与源码树](pr-patches.csv) · [逐 PR 验证](evidence/pr-verification.csv) · [私有 LM 结果](U26h.md) · [校验值](SHA256SUMS)

原清单含 66 份 Issue、44 份 PR。7 份 PR 有本地存档中的官方 Issue 编号。其余 37 份仅能确认问题标题，其中 35 份对应原有问题稿，2 份对应下列补充稿。MiniLM 双归约的根因尚未隔离，未关联修复 PR。

- [分支互换的回归测试需求](supplement/U09-issue.md) 对应 [测试 PR](prs/U09-pr.md)。#1797 是已有 PR。
- [本地指针访问需求](supplement/U16-issue.md) 对应 [接口 PR](prs/U16-pr.md)。#1111 描述的是 Ascend。

每份 PR 附有历史验证回执的浏览器截图。原始记录中的源码树、测试用例和校验值见对应表。截图是本次从已保存的回执生成的结果页，不是运行现场的终端图。测试结论及未覆盖范围与原版本一致。

离线索引可按问题类型、编号或依赖检索。编号和已上传的附件链接仅写入浏览器本地存储。网页复制的正文使用已填编号和图片链接，缺编号时保留问题标题及待补标记。ZIP 内的 Markdown 使用相对路径展示截图。

~~~mermaid
flowchart LR
 A["按目标选择设备库"] -->|链接到兼容位码| B["TLE raw 可执行"]
 B --> C["三种精度逐位正确"]
 D["向量 tanh 调用正确函数"] -->|数值| C
 E["物理行距和逐列回填"] -->|读取正确的数据| F["同址加载读写正确"]
 G["区分掩码及回填的缓存判定"] -->|避免错误复用| F
~~~

基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。41 份 PR 含 P800 KL3 设备回归，广播常量折叠、IR 重试与 TableGen 依赖三份仅有主机或离线验证。实测序列记录各自的构建条件，同一回执覆盖多个问题时只计一次。MiniLM 双归约仅有问题复现。

| 修复范围与 PR | 对应 Issue | 关系 | 依赖及原因 |
|---|---|---|---|
| [BF16 中点舍入、NaN 与共享加载 · #1643](updates/F24-pr.md) | [#1642](updates/F24-issue.md) | 独立 | 无其他修复依赖。中点取偶和 NaN 保留都由 BF16 写回路径决定。 |
| [SDNN 位码、行缓冲布局和事件同步 · sdnn](prs/sdnn-pr.md) | [M176](issues/M176-issue.md)、[M179](issues/M179-issue.md)、[M190](issues/M190-issue.md)、[U06](issues/U06-issue.md)、[U29c](issues/U29c-issue.md) | 数值与编译 | 完整行契约依赖 BF16 舍入与共享加载修复（#1643）。行布局和事件同步无法单独解决模式 3 在 1 行和 16 行时的编译失败。 |
| [SDNN 对象复制与 ABI 校验 · M188](prs/M188-pr.md) | [M188](issues/M188-issue.md) | 整数回归 | 对象复制与 ABI 校验可独立验证。完整整数回归依赖 SDNN 行处理中的 INT64 拆分，当前搬运路径需要两个 32 位字，更新对象本身不能完成该转换。 |
| [主机描述符展开、发射与写回 · U38](prs/U38-pr.md) | [U38](issues/U38-issue.md) | 构建上下文 | 当前补丁依赖 BF16 舍入修复（#1643）在 CMake 中增加的 `SDNNRounding.cpp` 条目。缺少该行时无法直接应用。描述符读写本身不依赖掩码统计修复。 |
| [按实际网格维度缓存回调 · D03](prs/D03-pr.md) | [D03](issues/D03-issue.md) | 范围重叠 | 无独立前置。按实际网格维度缓存回调的逻辑也包含在 JIT 绑定与缓存修复中。 |
| [JIT 参数绑定、回调与常量缓存键 · U33](prs/U33-pr.md) | [U33](issues/U33-issue.md)、[U34](issues/U34-issue.md)、[U35](issues/U35-issue.md)、[U36](issues/U36-issue.md) | 范围重叠 | 无独立前置。JIT 在绑定后已能取得实际网格维度，因此本修复也覆盖等价网格回调的缓存问题。 |
| [标量负零构造 · U37](prs/U37-pr.md) | [U37](issues/U37-issue.md) | 数值 | 依赖 JIT 按类型和浮点位型区分常量。若正负零共用缓存键，即使标量构造保留符号，命中缓存时仍可能执行正零内核。 |
| [SDNN 掩码统计、选择谓词与 BF16 常量 · rounding](prs/rounding-pr.md) | [M172](issues/M172-issue.md)、[M173](issues/M173-issue.md)、[M180](issues/M180-issue.md)、[U40](issues/U40-issue.md)、[U42](issues/U42-issue.md) | 数值与编译 | BF16 舍入和共享加载（#1643）支持完整行布局。统计依赖正确行距和跨引擎同步，避免读取旧值。负零填充还依赖 JIT 区分正负零及标量构造保留符号，否则会复用错误内核或丢失符号位。 |
| [等宽位重解释、浮点取负与正负零 · words](prs/words-pr.md) | [M171](issues/M171-issue.md)、[U39](issues/U39-issue.md)、[U44](issues/U44-issue.md) | 构建与数值 | 当前补丁沿用主机描述符展开的构建清单和绑定入口，后者的构建上下文来自 BF16 舍入修复（#1643）。取负已保留零的符号，但仍依赖 JIT 按位型区分正负零，否则会复用符号错误的内核。 |
| [核内张量描述符转换 · U13](prs/U13-pr.md) | [U13](issues/U13-issue.md) | 独立 | 无其他修复依赖。描述符的基址、行距及偏移可由内核内描述符转换直接提供给 DMA。 |
| [TLE 连续 BF16 全局块暂存 · U14](prs/U14-pr.md) | [U14](issues/U14-issue.md) | 功能 | 依赖核内张量描述符转换。BF16 暂存通过描述符发起 DMA，缺少基址、行距和偏移转换时，全局读写无法编译。 |
| [按轴归约的列布局与私有内存对齐 · U26e](prs/U26e-pr.md) | [U26e](issues/U26e-issue.md) | 共享实现 | 按轴归约可独立修复。它提供的私有 LM 64 字节对齐也用于同步复制，两条路径共用这项内存布局要求。 |
| [私有 LM 掩码写入与同步复制 · U26h](prs/U26h-pr.md) | [U26h](issues/U26h-issue.md) | 共享实现 | 宽块同步复制依赖私有 LM 的 64 字节对齐，否则行和可能混入旧值。整合修复已提供对齐，按轴归约修复也提供相同能力。这里不依赖归约算法本身。 |
| [跨列 DMA、物理行距与逐列回填 · M128](prs/M128-pr.md) | [M128](issues/M128-issue.md) | 范围重叠 | 无其他修复依赖。#1720 与 #1954 的谓词保护未覆盖跨列读取的物理行首、本地步幅和逐列回填。 |
| [同址加载的掩码与回填判定 · M198](prs/M198-pr.md) | [M198](issues/M198-issue.md) | 数值 | 实卡读写依赖跨行 DMA 的物理行距与逐列回填修复。缓存判定只能决定是否复用读取，无法纠正搬运时已经读错的行首或回填值。 |
| [低精度重载与标量、向量 tanh · M174](prs/M174-pr.md) | [M174](issues/M174-issue.md)、[M192](issues/M192-issue.md)、[M193](issues/M193-issue.md) | 功能互补 | 常规数学重载可独立验证。TLE raw 还依赖按当前目标选择设备库，否则链接器会读到不兼容的位码。饱和区处理与 FP32 tanh 修复共用实现。 |
| [TLE raw 按目标选择设备库 · M194](prs/M194-pr.md) | [M194](issues/M194-issue.md) | 功能互补 | 目标选库解决链接失败。TLE raw 的数值正确性还依赖低精度数学重载和向量 tanh 修复，否则即使链接成功，向量 tanh 仍会误调用余弦。 |
| [FP32 tanh 饱和与近零精度 · U05](prs/U05-pr.md) | [U05](issues/U05-issue.md) | 范围重叠 | FP32 tanh 可独立修复。低精度 tanh 也使用同一 FP32 实现，因而共享饱和区与近零处理逻辑。 |
| [多结果归约的尾掩码与空核计数 · M175](prs/M175-pr.md) | [M175](issues/M175-issue.md) | 范围重叠 | 有效计数依赖逐元素尾掩码和空核零计数，不依赖前缀扫描。窄块扫描的完整修复也包含这部分归约逻辑。 |
| [窄块写回、周期掩码与前缀扫描 · D05](prs/D05-pr.md) | [#1962](updates/D05-issue.md) | 内部配套 | 扫描依赖逐项读保护（#1954 对应逻辑），否则被屏蔽值会进入前缀。带孔尾块还依赖空核零计数及循环展开修正，避免误计或跨分支引用。完整修复已包含这些改动。 |
| [循环展开、索引布局与状态切片 · loops](prs/loops-pr.md) | [M103](issues/M103-issue.md)、[M119](issues/M119-issue.md)、[M135](issues/M135-issue.md)、[M140](issues/M140-issue.md)、[M141](issues/M141-issue.md)、[M169](issues/M169-issue.md)、[M31](issues/M31-issue.md)、[M32](issues/M32-issue.md) | 范围重叠 | 无其他修复依赖。索引、常量和循环状态必须按同一宽度切片，否则类型不一致。其中常量和分支处理也用于窄块扫描。 |
| [解释器向零舍入和 FP64 直接写回 · M202](prs/M202-pr.md) | [M202](issues/M202-issue.md)、[M203](issues/M203-issue.md) | 独立 | 无其他修复依赖。向零舍入和 FP64 直接写回都由解释器处理，设备只参与存储对照。 |
| MiniLM 掩码双归约的错误候选（仅复现） | [M158](issues/M158-issue.md) | 仅复现 | 基线复现依赖 SM86 兼容参数映射到 KL3 的修复，否则编译停在不存在的 `xpu86` 目标。目标选择不能修正双归约的错误计数。 |
| [cluster 路径的 FP32 exp2 底数 · F17](prs/F17-pr.md) | [#1248](updates/F17-issue.md) | 代码交叠 | 底数转换可独立修复。它和 BF16 舍入修复（#1643）改动同一降层文件，但指数底数不依赖 BF16 舍入。 |
| [SDNN 周期读取和跨行扩宽 · #1465](updates/F21-pr.md) | [#1458](updates/F21-issue.md) | 独立 | 无其他源码修复依赖。周期分段与跨行偏移由同一读取路径处理，实测范围限于本次使用的 SDNN 预编译对象。 |
| [广播常量折叠的类型检查 · #1641](updates/F22-pr.md) | [#1640](updates/F22-issue.md) | 独立 | 无其他修复依赖。断言发生在广播常量折叠阶段，源和目标元素类型均可在编译时取得。 |
| [KL3 向量指数的成组搬运 · #1646](updates/N01-pr.md) | [#1645](updates/N01-issue.md) | 独立 | 无其他修复依赖。成组搬运只改变 FP32 通道的取放方式，指数函数的计算规则不变。 |
| [SDNN SiLU 查表和缓存 · #1652](updates/U07-pr.md) | [#1651](updates/U07-issue.md) | 独立 | 无其他修复依赖。SiLU 表项与步长缓存键由 SDNN 后端维护，KL3 FP32 路径不依赖公开 exp2 的性能修复。 |
| [长内核名的缓存与 ELF 文件名 · M09](prs/M09-pr.md) | [M09](issues/M09-issue.md) | 代码交叠 | 长文件名可独立修复。它和 BF16 舍入修复（#1643）都改动 `triton_xpu.cc`，重叠仅涉及源码上下文。 |
| [Softmax 物理行距与标量写回窗口 · M124](prs/M124-pr.md) | [M124](issues/M124-issue.md) | 代码交叠 | 物理行距与列窗口可独立修复。BF16 舍入修复（#1643）涉及同一写回文件，但不决定行首地址。 |
| [连续 FP32 激活的双缓冲预取 · U19](prs/U19-pr.md) | [U19](issues/U19-issue.md) | 代码交叠 | 双缓冲预取可独立验证。它和 BF16 舍入修复（#1643）共用后端绑定文件，预取本身不依赖舍入规则。 |
| [Add + LayerNorm 交换分支回归 · U09](prs/U09-pr.md) | [补充稿](supplement/U09-issue.md) | 已有功能 | 依托 #1797 修复后的分支布局。这里验证互换分支后仍能在完整网格上正确写回，仅增加测试。 |
| [XPU 的 TLE DSA 本地指针接口 · U16](prs/U16-pr.md) | [补充稿](supplement/U16-issue.md) | 已有功能 | 复用 XPU 既有的本地分配和索引接口。#1111 涉及 Ascend，XPU 本地指针不依赖该后端的实现。 |
| [公开 FP32 exp2 的正溢出与精度 · U24](prs/U24-pr.md) | [U24](issues/U24-issue.md) | 独立 | 无其他修复依赖。公开设备函数和 #1248 中的 cluster 底数转换走不同路径，正溢出发生在设备函数内部。 |
| [私有 LM 掩码加载和回填 · U26b](prs/U26b-pr.md) | [U26b](issues/U26b-issue.md) | 独立 | 掩码读取只依赖指针、谓词和回填值的布局一致。写入保护与同步复制屏障不参与该加载路径。 |
| [短 DMA 复制后的描述符填充 · U26c](prs/U26c-pr.md) | [U26c](issues/U26c-issue.md) | 独立 | 短 DMA 的尾部填充取决于描述符的零或 NaN 语义，与整块同步复制前的旧写入处理无关。 |
| [标量 erf 的除法精度与符号零 · M139](prs/M139-pr.md) | [M139](issues/M139-issue.md) | 独立 | 无其他修复依赖。除法精度和零的符号均由设备库标量 erf 表达式决定，调用方无需提供额外信息。 |
| [IR 重试与预算下限 · M168](prs/M168-pr.md) | [M168](issues/M168-issue.md) | 独立 | 无其他修复依赖。编译入口保留原始 IR 和预算，重试时可以重新解析并限制预算下限。 |
| [分析目标的 TableGen 依赖 · M189](prs/M189-pr.md) | [M189](issues/M189-issue.md) | 构建依赖 | 依赖核心和 GPU 两组 TableGen 生成头文件。仅声明核心目标时，冷构建仍可能找不到 `CTAEncodingAttr.h.inc`。本修复包含两组声明。 |
| [短行向量宽度与多行 DMA 保护 · M197](prs/M197-pr.md) | [M197](issues/M197-issue.md) | 内部配套 | 短行向量宽度与逐行 DMA 保护缺一不可。前者避免零宽向量，后者避免末块跨行越界，两项都在本修复内。 |
| [二维短行逐点核的按行分派 · M68](prs/M68-pr.md) | [M68](issues/M68-issue.md) | 独立 | 无其他修复依赖。逐点核的问题发生在列核心分派阶段，与短行 Softmax 的向量选择和 DMA 保护不同。 |
| [在线 Softmax 行索引布局 · U08a](prs/U08a-pr.md) | [U08a](issues/U08a-issue.md) | 独立 | 无其他修复依赖。地址偏移的行索引来源可从写回指针恢复，归约算法不受影响。 |
| [SM86 兼容参数的 KL3 目标选择 · U12](prs/U12-pr.md) | [U12](issues/U12-issue.md) | 已有功能 | 依赖驱动返回实际 KL3 目标。SM86 只是兼容参数，不能直接作为 XPU 架构号。该查询接口已存在。 |
| [教程 LayerNorm 的 FP32 中心化 · U20](prs/U20-pr.md) | [U20](issues/U20-issue.md) | 独立 | 无其他修复依赖。误差出在教程前向对大偏置输入的直接求和，未经过 XDNN 的分块归约。 |
| [轮转缓冲区的指针地址空间 · U27a](prs/U27a-pr.md) | [U27a](issues/U27a-issue.md) | 独立 | 无其他修复依赖。当前轮转缓冲区已携带正确地址空间，地址计算可直接沿用其指针类型。 |
