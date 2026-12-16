# FlagTree · P800 KL3 问题、修复编号与验证

[离线浏览和复制](index.html) · [依赖编号对照](dependency-refs.csv) · [PR 与问题对应表](issue-links.csv) · [原 110 份稿件](screening.csv) · [复现命令](reproduction.md) · [补丁与源码树](pr-patches.csv) · [逐 PR 验证](evidence/pr-verification.csv) · [私有 LM 结果](U26h.md) · [校验值](SHA256SUMS)

依赖栏只列当前修复或所注明的验收路径必需的外部修复。没有外部依赖时写“无”。`#` 表示本地存档中的官方编号，`Issue 稿` 和 `PR 稿` 表示本地稿号。点击正文中的稿件编号可跳到对应文档。填写官方编号后，网页和复制内容会同步显示。离线文件保留生成时的编号。

原清单含 66 份 Issue、44 份 PR。7 份 PR 有本地存档中的官方 Issue 编号。其余 37 份仅能确认问题标题，其中 35 份对应原有问题稿，2 份对应下列补充稿。MiniLM 双归约的根因尚未隔离，未关联修复 PR。

- [分支互换的回归测试需求](supplement/U09-issue.md) 对应 [测试 PR](prs/U09-pr.md)。
- [本地指针访问需求](supplement/U16-issue.md) 对应 [接口 PR](prs/U16-pr.md)。

每份 PR 附有历史验证回执的浏览器截图。原始记录中的源码树、测试用例和校验值见对应表。截图是本次从已保存的回执生成的结果页，不是运行现场的终端图。测试结论及未覆盖范围与原版本一致。

离线索引可按问题类型、编号或依赖检索。编号和已上传的附件链接仅写入浏览器本地存储。网页复制的正文使用已填编号和图片链接，缺编号时保留问题标题及待补标记。ZIP 内的 Markdown 使用相对路径展示截图。

~~~mermaid
flowchart LR
 A["按目标选择设备库 · M194"] -->|链接到兼容位码| B["TLE raw 可执行"]
 B --> C["三种精度逐位正确"]
 D["向量 tanh · M193 / PR 稿 M174"] -->|数值| C
 E["物理行距和逐列回填 · M128"] -->|读取正确的数据| F["同址加载读写正确"]
 G["缓存判定 · M198"] -->|避免错误复用| F
~~~

基线为 `c4133920ea8851ec60f756f3c8b2a75425b7c778`。41 份 PR 含 P800 KL3 设备回归，广播常量折叠、IR 重试与 TableGen 依赖三份仅有主机或离线验证。实测序列记录各自的构建条件，同一回执覆盖多个问题时只计一次。MiniLM 双归约仅有问题复现。

| 修复范围与 PR | 对应 Issue | 修复的依赖关系 |
|---|---|---|
| [BF16 中点舍入、NaN 与共享加载 · #1643](updates/F24-pr.md) | [#1642](updates/F24-issue.md) | 无 |
| [SDNN 位码、行缓冲布局和事件同步 · sdnn](prs/sdnn-pr.md) | [M176](issues/M176-issue.md)、[M179](issues/M179-issue.md)、[M190](issues/M190-issue.md)、[U06](issues/U06-issue.md)、[U29c](issues/U29c-issue.md) | BF16 行处理需要舍入与共享加载修复（Issue #1642，PR #1643），否则模式 3 的 1 行和 16 行用例无法编译。 |
| [SDNN 对象复制与 ABI 校验 · M188](prs/M188-pr.md) | [M188](issues/M188-issue.md) | 完整整数回归需要 SDNN 的 INT64 搬运修复（Issue 稿 M190，PR 稿 sdnn），才能把一个 64 位整数拆成两个 32 位字传输。 |
| [主机描述符展开、发射与写回 · U38](prs/U38-pr.md) | [U38](issues/U38-issue.md) | 主机描述符补丁需要 BF16 舍入修复（Issue #1642，PR #1643）在 CMake 中添加的 `SDNNRounding.cpp` 条目，否则补丁无法直接应用。 |
| [按实际网格维度缓存回调 · D03](prs/D03-pr.md) | [D03](issues/D03-issue.md) | 无 |
| [JIT 参数绑定、回调与常量缓存键 · U33](prs/U33-pr.md) | [U33](issues/U33-issue.md)、[U34](issues/U34-issue.md)、[U35](issues/U35-issue.md)、[U36](issues/U36-issue.md) | 无 |
| [标量负零构造 · U37](prs/U37-pr.md) | [U37](issues/U37-issue.md) | JIT 常量缓存键修复（Issue 稿 U36，PR 稿 U33）按位型区分正负零，避免错误复用另一符号的内核。 |
| [SDNN 掩码统计、选择谓词与 BF16 常量 · rounding](prs/rounding-pr.md) | [M172](issues/M172-issue.md)、[M173](issues/M173-issue.md)、[M180](issues/M180-issue.md)、[U40](issues/U40-issue.md)、[U42](issues/U42-issue.md) | BF16 舍入修复（Issue #1642，PR #1643）提供 `SDNNRounding.cpp`，当前修复在其中处理掩码统计、选择谓词和常量填充。掩码统计需要 SDNN 行布局和跨引擎同步修复（Issue 稿 U06，Issue 稿 M179，PR 稿 sdnn），否则可能读错行或读到未更新的值。JIT 常量缓存键修复（Issue 稿 U36，PR 稿 U33）按位型区分正负零，避免错误复用另一符号的内核。标量负零构造修复（Issue 稿 U37，PR 稿 U37）保留符号位，避免负零在填充前变成正零。 |
| [等宽位重解释、浮点取负与正负零 · words](prs/words-pr.md) | [M171](issues/M171-issue.md)、[U39](issues/U39-issue.md)、[U44](issues/U44-issue.md) | 位运算补丁用 BF16 舍入修复（Issue #1642，PR #1643）添加的 `SDNNRounding.cpp` 和主机描述符修复（Issue 稿 U38，PR 稿 U38）添加的 `KL3Storage.cpp` 定位新增条目，缺少这些行时补丁无法直接应用。JIT 常量缓存键修复（Issue 稿 U36，PR 稿 U33）按位型区分正负零，避免错误复用另一符号的内核。 |
| [核内张量描述符转换 · U13](prs/U13-pr.md) | [U13](issues/U13-issue.md) | 无 |
| [TLE 连续 BF16 全局块暂存 · U14](prs/U14-pr.md) | [U14](issues/U14-issue.md) | BF16 暂存需要核内张量描述符转换（Issue 稿 U13，PR 稿 U13），才能把基址、行距和偏移传给 DMA。 |
| [按轴归约的列布局与私有内存对齐 · U26e](prs/U26e-pr.md) | [U26e](issues/U26e-issue.md) | 无 |
| [私有 LM 掩码写入与同步复制 · U26h](prs/U26h-pr.md) | [U26h](issues/U26h-issue.md) | 无 |
| [跨列 DMA、物理行距与逐列回填 · M128](prs/M128-pr.md) | [M128](issues/M128-issue.md) | 无 |
| [同址加载的掩码与回填判定 · M198](prs/M198-pr.md) | [M198](issues/M198-issue.md) | 跨行 DMA 的行距与逐列回填修复（Issue 稿 M128，PR 稿 M128）保证读到正确的行首和回填值，避免缓存复用错误数据。 |
| [低精度重载与标量、向量 tanh · M174](prs/M174-pr.md) | [M174](issues/M174-issue.md)、[M192](issues/M192-issue.md)、[M193](issues/M193-issue.md) | TLE raw 链接需要按目标选择设备库（Issue 稿 M194，PR 稿 M194），否则会读入不兼容的位码。 |
| [TLE raw 按目标选择设备库 · M194](prs/M194-pr.md) | [M194](issues/M194-issue.md) | TLE raw 的数值计算需要低精度数学重载和向量 tanh 修复（Issue 稿 M174，Issue 稿 M193，PR 稿 M174），否则向量 tanh 会误调用余弦。 |
| [FP32 tanh 饱和与近零精度 · U05](prs/U05-pr.md) | [U05](issues/U05-issue.md) | 无 |
| [多结果归约的尾掩码与空核计数 · M175](prs/M175-pr.md) | [M175](issues/M175-issue.md) | 无 |
| [窄块写回、周期掩码与前缀扫描 · D05](prs/D05-pr.md) | [#1962](updates/D05-issue.md) | 无 |
| [循环展开、索引布局与状态切片 · loops](prs/loops-pr.md) | [M103](issues/M103-issue.md)、[M119](issues/M119-issue.md)、[M135](issues/M135-issue.md)、[M140](issues/M140-issue.md)、[M141](issues/M141-issue.md)、[M169](issues/M169-issue.md)、[M31](issues/M31-issue.md)、[M32](issues/M32-issue.md) | 无 |
| [解释器向零舍入和 FP64 直接写回 · M202](prs/M202-pr.md) | [M202](issues/M202-issue.md)、[M203](issues/M203-issue.md) | 无 |
| MiniLM 掩码双归约的错误候选（仅复现） | [M158](issues/M158-issue.md) | 无 |
| [cluster 路径的 FP32 exp2 底数 · F17](prs/F17-pr.md) | [#1248](updates/F17-issue.md) | 无 |
| [SDNN 周期读取和跨行扩宽 · #1465](updates/F21-pr.md) | [#1458](updates/F21-issue.md) | 无 |
| [广播常量折叠的类型检查 · #1641](updates/F22-pr.md) | [#1640](updates/F22-issue.md) | 无 |
| [KL3 向量指数的成组搬运 · #1646](updates/N01-pr.md) | [#1645](updates/N01-issue.md) | 无 |
| [SDNN SiLU 查表和缓存 · #1652](updates/U07-pr.md) | [#1651](updates/U07-issue.md) | 无 |
| [长内核名的缓存与 ELF 文件名 · M09](prs/M09-pr.md) | [M09](issues/M09-issue.md) | 无 |
| [Softmax 物理行距与标量写回窗口 · M124](prs/M124-pr.md) | [M124](issues/M124-issue.md) | 无 |
| [连续 FP32 激活的双缓冲预取 · U19](prs/U19-pr.md) | [U19](issues/U19-issue.md) | 无 |
| [Add + LayerNorm 交换分支回归 · U09](prs/U09-pr.md) | [补充稿](supplement/U09-issue.md) | 无 |
| [XPU 的 TLE DSA 本地指针接口 · U16](prs/U16-pr.md) | [补充稿](supplement/U16-issue.md) | 无 |
| [公开 FP32 exp2 的正溢出与精度 · U24](prs/U24-pr.md) | [U24](issues/U24-issue.md) | 无 |
| [私有 LM 掩码加载和回填 · U26b](prs/U26b-pr.md) | [U26b](issues/U26b-issue.md) | 无 |
| [短 DMA 复制后的描述符填充 · U26c](prs/U26c-pr.md) | [U26c](issues/U26c-issue.md) | 无 |
| [标量 erf 的除法精度与符号零 · M139](prs/M139-pr.md) | [M139](issues/M139-issue.md) | 无 |
| [IR 重试与预算下限 · M168](prs/M168-pr.md) | [M168](issues/M168-issue.md) | 无 |
| [分析目标的 TableGen 依赖 · M189](prs/M189-pr.md) | [M189](issues/M189-issue.md) | 无 |
| [短行向量宽度与多行 DMA 保护 · M197](prs/M197-pr.md) | [M197](issues/M197-issue.md) | 无 |
| [二维短行逐点核的按行分派 · M68](prs/M68-pr.md) | [M68](issues/M68-issue.md) | 无 |
| [在线 Softmax 行索引布局 · U08a](prs/U08a-pr.md) | [U08a](issues/U08a-issue.md) | 无 |
| [SM86 兼容参数的 KL3 目标选择 · U12](prs/U12-pr.md) | [U12](issues/U12-issue.md) | 无 |
| [教程 LayerNorm 的 FP32 中心化 · U20](prs/U20-pr.md) | [U20](issues/U20-issue.md) | 无 |
| [轮转缓冲区的指针地址空间 · U27a](prs/U27a-pr.md) | [U27a](issues/U27a-issue.md) | 无 |
