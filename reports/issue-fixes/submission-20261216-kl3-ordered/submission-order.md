# FlagTree · Issue 与 PR 提交顺序

[查看可复制正文](index.html) · [逐组对照表](submission-order.csv) · [验收树及补丁](pr-patches.csv) · [复现命令](reproduction.md)

按问题名称选择一组。先登记相应 Issue，已有编号直接更新。依赖关系中的提交顺序是建议，只有注明需要先合入的改动才是该路线的前置。并行组可同时送审。每组从各自的验证基线出发，不能将所有 PR 串成一条合并队列。

~~~mermaid
flowchart TB
  A["#1643 BF16 舍入与共享加载"] --> B["SDNN 行布局与同步"]
  A --> C["主机描述符展开"]
  B --> D["掩码统计与 BF16 填充"]
  E["JIT 区分常量位型"] --> F["保留标量负零"]
  F --> D
  C --> G["等宽位运算与取负，含负零构造"]
  G --> H["仅追加不改驱动的 JIT 增量"]
  I["跨行 DMA 与逐列回填"] --> J["同址加载缓存判定"]
  K["核内描述符转换"] --> L["BF16 全局块暂存"]
  M["按目标选库"] --> P["共同验证 raw 数值"]
  N["低精度重载与 tanh"] --> P
~~~

## 提交顺序与测试顺序的区别

- **掩码统计与 BF16 填充**。建议两条前置路线都完成后再提交。原[实测顺序](series/r3-full.series)先放统计与填充，再放 JIT 和负零构造。已有顺序核对表明，将统计与填充移到最后仍得到 `7f0466a64bce`。共用同一份结果。
- **位重解释和取负**。主机描述符和完整 JIT 修复都修改驱动。按[实测顺序](series/short-words-jit.series)保留描述符驱动，位运算已带负零构造，只取[不改驱动的缓存键增量](patches/jit-after-typed.patch)。不要叠加完整 JIT 和负零补丁。
- **SDNN 对象安装**。只验整数时可先用[独立行修复](patches/U06-U29c.patch)，[两片路线](series/r3-obj2.series)到达 `92e9ddd8d5e4`。若已合入 #1643，按[三片路线](series/r3-obj.series)到达 `0065cddfc93f`。两棵树分别有回执。下方“SDNN 位码、行缓冲布局和事件同步”正文针对包含 BF16 的完整范围。
- **私有 LM 掩码写入**。可直接提交带对齐的整合修复。若也提交按轴归约，先合入归约，再用不含对齐改动的写入增量。[两条路线和测试补丁](U26h.md)分别列明。
- **已有改动重叠**。文中提到“只补差异”时，需核对目标分支已包含的内容。未列入实测顺序的适配版本不能沿用其他树的验证结果。


## BF16 中点舍入、NaN 与共享加载

可独立修复。共享加载和写回的舍入规则是后续 SDNN 行处理的基础。

- **Issue**　先在 Issue #1642 补充中点和 NaN 反例。
- **PR**　再更新 PR #1643，修正 BF16 就近取偶及共享加载。

Issue 稿　[#1642 P800 转换 BF16 时中点舍入错误，NaN 可能变成无穷](updates/F24-issue.md)

PR 稿　[#1643 Preserve KL3 BF16 rounding and NaNs in cluster and SDNN stores](updates/F24-pr.md)

相关稿件　SDNN 位码、行缓冲布局和事件同步（[Issue M176](issues/M176-issue.md)、[Issue M179](issues/M179-issue.md)、[Issue M190](issues/M190-issue.md)、[Issue U06](issues/U06-issue.md)、[Issue U29c](issues/U29c-issue.md)、[PR sdnn](prs/sdnn-pr.md)） · 主机描述符展开、发射与写回（[Issue U38](issues/U38-issue.md)、[PR U38](prs/U38-pr.md)）

实测顺序　[F24.patch](series/F24.series)　树 `66d09722e55e`

## SDNN 位码、行缓冲布局和事件同步

依赖 BF16 正确舍入和共享加载，否则模式 3 的 1 行与 16 行用例无法编译。

- **Issue**　先更新 Issue #1642，再分别登记归一化错值、链接失败、两类事件错误和 INT64 搬运这 5 份 Issue。
- **PR**　先合入 BF16 舍入 PR #1643，再提交统一位码、行布局、事件同步与整数搬运的 PR。

Issue 稿　[跨核同步事件编号超限](issues/M176-issue.md) · [同核不同引擎缺少统计完成依赖](issues/M179-issue.md) · [SDNN 不支持同类型 INT64 搬运](issues/M190-issue.md) · [相同输入的多行仿射 LayerNorm 与 eager FP32 严重偏离](issues/U06-issue.md) · [归一化内核无法链接 math_rsqrt，替换表达式后仍有错值](issues/U29c-issue.md)

PR 稿　[XPU 匹配 SDNN 位码并统一行缓冲区的布局与同步](prs/sdnn-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[F24.patch → rows-after-1643.patch](series/rows-after-1643.series)　树 `58197745e7fd`

## SDNN 对象复制与 ABI 校验

对象复制和 ABI 校验可独立检查。整数回归需将 INT64 拆成两个 32 位字，仅换对象仍无法编译。

- **Issue**　先报 INT64 搬运失败 Issue，再报旧对象造成 INT32 错值的 Issue。
- **PR**　先合入 SDNN 行修复 PR，再提交对象安装与 ABI 校验 PR。行修复可独立用于整数回归，已有 BF16 舍入 PR #1643 时用对应适配版。

Issue 稿　[旧 SDNN 依赖对 INT32 复制执行转换](issues/M188-issue.md)

PR 稿　[XPU 安装匹配的 SDNN 目标对象并在配置阶段检查 ABI](prs/M188-pr.md)

相关稿件　SDNN 位码、行缓冲布局和事件同步（[Issue M176](issues/M176-issue.md)、[Issue M179](issues/M179-issue.md)、[Issue M190](issues/M190-issue.md)、[Issue U06](issues/U06-issue.md)、[Issue U29c](issues/U29c-issue.md)、[PR sdnn](prs/sdnn-pr.md)） · BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[U06-U29c.patch → M188.patch](series/r3-obj2.series)　树 `92e9ddd8d5e4`

## 主机描述符展开、发射与写回

描述符补丁在 CMake 中以 `SDNNRounding.cpp` 为定位行。BF16 舍入修复先加入该行即可，无需等待掩码统计修复。

- **Issue**　先更新 Issue #1642，再报主机描述符读写失败。
- **PR**　先合入 BF16 舍入 PR #1643，再提交描述符展开与发射参数同步 PR。

Issue 稿　[主机描述符直接读写未降层](issues/U38-issue.md)

PR 稿　[XPU 展开主机描述符并同步发射签名](prs/U38-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[F24.patch → U38-after-rounding.patch](series/short-U38.series)　树 `a04cba8716a9`

## 按实际网格维度缓存回调

网格求值可单独修复，完整 JIT 缓存修复也包含相同逻辑。

- **Issue**　先报相同网格重复编译的 Issue。
- **PR**　只修网格时提交网格缓存 PR。若同时提交 JIT 绑定与缓存 PR，将该 Issue 关联到后者，省去重复改动。

Issue 稿　[返回相同启动网格的新回调会重复创建编译缓存](issues/D03-issue.md)

PR 稿　[Cache XPU callable grids by their resolved dimensions](prs/D03-pr.md)

相关稿件　JIT 参数绑定、回调与常量缓存键（[Issue U33](issues/U33-issue.md)、[Issue U34](issues/U34-issue.md)、[Issue U35](issues/U35-issue.md)、[Issue U36](issues/U36-issue.md)、[PR U33](prs/U33-pr.md)）

实测顺序　[D03.patch](series/D03.series)　树 `95c4f5ab9b41`

## JIT 参数绑定、回调与常量缓存键

可独立修复。本改动已按维度缓存网格，也为后续标量修复提供区分正负零的缓存键。

- **Issue**　先分别提交关键字绑定、旧核复用、预编译回调、常量键冲突 4 份 Issue。
- **PR**　再提交一份 JIT 绑定与缓存 PR，无需另合网格缓存 PR。

Issue 稿　[预热后关键字调用重复绑定](issues/U33-issue.md) · [网格代理复用过期的核](issues/U34-issue.md) · [预编译回调访问缺失选项](issues/U35-issue.md) · [JIT 常量类型与零符号发生键冲突](issues/U36-issue.md)

PR 稿　[XPU 修正 JIT 网格代理的绑定、缓存与钩子](prs/U33-pr.md)

相关稿件　按实际网格维度缓存回调（[Issue D03](issues/D03-issue.md)、[PR D03](prs/D03-pr.md)）

实测顺序　[U33.patch](series/U33.series)　树 `307342cee8ef`

## 标量负零构造

JIT 必须先按类型和浮点位型区分常量，否则即使构造出负零，缓存命中仍可能复用正零内核。

- **Issue**　先报 JIT 常量键冲突 Issue，再报标量负零丢失。
- **PR**　先合入 JIT 缓存键修复 PR，再提交保留负零符号的标量构造 PR。

Issue 稿　[构造标量时丢失负零](issues/U37-issue.md)

PR 稿　[XPU 显式构造浮点常量时保留负零](prs/U37-pr.md)

相关稿件　JIT 参数绑定、回调与常量缓存键（[Issue U33](issues/U33-issue.md)、[Issue U34](issues/U34-issue.md)、[Issue U35](issues/U35-issue.md)、[Issue U36](issues/U36-issue.md)、[PR U33](prs/U33-pr.md)）

实测顺序　[U33.patch → U37.patch](series/sign.series)　树 `4b71545f43e6`

## SDNN 掩码统计、选择谓词与 BF16 常量

统计需要正确的行距与跨引擎同步，负零填充需要 JIT 区分零符号且标量构造保留符号。两条路径缺一不可。

- **Issue**　先更新 Issue #1642，登记行同步、常量键冲突和负零丢失，再报统计、谓词、填充和字面量问题。
- **PR**　先分别合入两组 PR（BF16 舍入 #1643 → SDNN 行布局与同步，JIT 缓存键 → 标量负零构造），再提交统计与填充 PR。

Issue 稿　[SDNN 无法降低掩码单样本 Welford](issues/M172-issue.md) · [单元素选择的常量真分支使编译退出](issues/M173-issue.md) · [掩码样本复用时覆盖二阶矩输入](issues/M180-issue.md) · [SDNN 填充 BF16 常量失败](issues/U40-issue.md) · [BF16 字面量被提前截断](issues/U42-issue.md)

PR 稿　[XPU 保留 BF16 常量位型并规范化 SDNN 的选择与掩码统计](prs/rounding-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)） · SDNN 位码、行缓冲布局和事件同步（[Issue M176](issues/M176-issue.md)、[Issue M179](issues/M179-issue.md)、[Issue M190](issues/M190-issue.md)、[Issue U06](issues/U06-issue.md)、[Issue U29c](issues/U29c-issue.md)、[PR sdnn](prs/sdnn-pr.md)） · JIT 参数绑定、回调与常量缓存键（[Issue U33](issues/U33-issue.md)、[Issue U34](issues/U34-issue.md)、[Issue U35](issues/U35-issue.md)、[Issue U36](issues/U36-issue.md)、[PR U33](prs/U33-pr.md)） · 标量负零构造（[Issue U37](issues/U37-issue.md)、[PR U37](prs/U37-pr.md)）

实测顺序　[F24.patch → rows-after-1643.patch → rounding-after-1643.patch → U33.patch → U37.patch](series/r3-full.series)　树 `7f0466a64bce`

## 等宽位重解释、浮点取负与正负零

位运算沿用主机描述符的构建与绑定代码。完整 JIT 修复与描述符驱动冲突，只取区分正负零所需的缓存键改动。

- **Issue**　先更新 Issue #1642，登记描述符、常量键和负零问题，再报位转换、取负与载荷拓宽错误。
- **PR**　PR 顺序为 BF16 舍入 #1643 → 描述符展开 → 位运算（已含负零构造）→ 不改驱动的 JIT 缓存键增量。

Issue 稿　[导入的等宽张量位转换被拒绝](issues/M171-issue.md) · [逐元素取负丢失零符号](issues/U39-issue.md) · [BF16 位重解释前被拓宽](issues/U44-issue.md)

PR 稿　[XPU 在类型提升前保留取负符号与等宽张量的位型](prs/words-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)） · 主机描述符展开、发射与写回（[Issue U38](issues/U38-issue.md)、[PR U38](prs/U38-pr.md)） · JIT 参数绑定、回调与常量缓存键（[Issue U33](issues/U33-issue.md)、[Issue U34](issues/U34-issue.md)、[Issue U35](issues/U35-issue.md)、[Issue U36](issues/U36-issue.md)、[PR U33](prs/U33-pr.md)） · 标量负零构造（[Issue U37](issues/U37-issue.md)、[PR U37](prs/U37-pr.md)）

实测顺序　[F24.patch → U38-after-rounding.patch → words-after-U38.patch → jit-after-typed.patch](series/short-words-jit.series)　树 `bd35dd6fb9c3`

## 核内张量描述符转换

可独立修复。后续 BF16 全局读写会通过描述符 DMA 暂存数据，需要先能转换核内创建的描述符。

- **Issue**　先报带行距和偏移的 BF16 复制失败 Issue。
- **PR**　再提交核内描述符转换 PR，之后才接入全局读写暂存。

Issue 稿　[核内构造描述符后，带行距的 BF16 DMA 复制无法编译](issues/U13-issue.md)

PR 稿　[Lower in-kernel tensor descriptors for XPU TLE DMA](prs/U13-pr.md)

相关稿件　TLE 连续 BF16 全局块暂存（[Issue U14](issues/U14-issue.md)、[PR U14](prs/U14-pr.md)）

实测顺序　[U13.patch](series/U13.series)　树 `25d142afb641`

## TLE 连续 BF16 全局块暂存

暂存路径用核内描述符发起 DMA。若不能转换基址、行距和偏移，BF16 全局块仍无法读写。

- **Issue**　先报核内描述符复制失败 Issue，再报 Bias + GELU 类型错误。
- **PR**　先合入核内描述符转换 PR，再提交连续 BF16 全局块暂存 PR。

Issue 稿　[BF16 Bias + GELU 使用普通全局指针时在类型转换阶段失败](issues/U14-issue.md)

PR 稿　[Stage dense BF16 global tiles through descriptor DMA in TLE kernels](prs/U14-pr.md)

相关稿件　核内张量描述符转换（[Issue U13](issues/U13-issue.md)、[PR U13](prs/U13-pr.md)）

实测顺序　[U13.patch → U14.patch](series/U14.series)　树 `b23479bb2436`

## 按轴归约的列布局与私有内存对齐

按轴归约可独立修复。它提供的 64 字节对齐也能供私有 LM 同步复制复用。

- **Issue**　先报沿轴归约丢列 Issue。
- **PR**　再提交保留输出列和对齐缓存的 PR。若同时修掩码写入，后者只提交未覆盖的写入和同步改动。

Issue 稿　[普通 8×1024 沿轴 0 归约被缩成 128 列，导致编译失败](issues/U26e-issue.md)

PR 稿　[Preserve output columns in ordinary and TLE KL3 reductions](prs/U26e-pr.md)

相关稿件　私有 LM 掩码写入与同步复制（[Issue U26h](issues/U26h-issue.md)、[PR U26h](prs/U26h-pr.md)）

实测顺序　[U26e.patch](series/U26e.series)　树 `143f9c8e1802`

## 私有 LM 掩码写入与同步复制

宽块同步复制依赖私有 LM 的 64 字节对齐，否则行和会混入旧值。整合版已包含对齐。

- **Issue**　如同时修复按轴归约，先报归约丢列 Issue，再报掩码写入与行和错误。只修写入时直接报后者。
- **PR**　基线直接提交含对齐的写入 PR。两项都提交时，先合入按轴归约 PR，再提交不重复对齐的写入增量 PR。

Issue 稿　[Masked private LM stores fail verification and wide tiles can produce incorrect row sums on KL3](issues/U26h-issue.md)

PR 稿　[Preserve masked private LM writes and synchronous copy ordering on XPU](prs/U26h-pr.md)

相关稿件　按轴归约的列布局与私有内存对齐（[Issue U26e](issues/U26e-issue.md)、[PR U26e](prs/U26e-pr.md)）

实测顺序　[U26h-integrated.patch](series/U26h.series)　树 `4b16e17dab15`

## 跨列 DMA、物理行距与逐列回填

可独立修复。#1720 和 #1954 的谓词保护未处理物理行首与本地步幅，不能代替本修复。

- **Issue**　先提交跨列掩码与未知行距 Issue，关联 #1707。
- **PR**　再提交跨行搬运与回填 PR。已有逐项读保护时只补差异，之后才能验收同址加载缓存。

Issue 稿　[跨列掩码及未知行距读错数据，补充 #1720 和 #1954 未覆盖的反例](issues/M128-issue.md)

PR 稿　[XPU 保留跨行物理地址、连续本地槽位和逐列回填](prs/M128-pr.md)

相关稿件　同址加载的掩码与回填判定（[Issue M198](issues/M198-issue.md)、[PR M198](prs/M198-pr.md)）

实测顺序　[M128.patch](series/M128.series)　树 `d2bb3e6be229`

## 同址加载的掩码与回填判定

缓存只能决定是否复用读取，无法纠正 DMA 已读错的物理行首或回填值。

- **Issue**　先提交跨列掩码与未知行距 Issue，再提交同址加载误复用 Issue。
- **PR**　先合入修正物理行距与逐列回填的 PR，再提交按掩码和回填值限制缓存复用的 PR。

Issue 稿　[同址加载可能复用不同掩码或回填值](issues/M198-issue.md)

PR 稿　[XPU 仅合并掩码和回填语义相同的加载](prs/M198-pr.md)

相关稿件　跨列 DMA、物理行距与逐列回填（[Issue M128](issues/M128-issue.md)、[PR M128](prs/M128-pr.md)）

实测顺序　[M128.patch → M198.patch](series/dep198-M128.series)　树 `69b1ca5590bc`

## 低精度重载与标量、向量 tanh

常规数学用例可独立通过，TLE raw 还需按目标选库，否则链接器会读入不兼容位码。

- **Issue**　先分别登记低精度重载、标量 tanh、向量 tanh 和目标库混用 4 份 Issue。
- **PR**　数学函数 PR 和目标选库 PR 可并行提交，合入顺序不限。已有 tanh 饱和修复时只补差异。

Issue 稿　[KL3 低精度数学函数缺少重载](issues/M174-issue.md) · [历史 FP16 标量 tanh 路径触发未对齐错误](issues/M192-issue.md) · [hvtanh 两个半向量误用余弦](issues/M193-issue.md)

PR 稿　[XPU 补齐低精度数学函数并修正两条 tanh 路径](prs/M174-pr.md)

相关稿件　TLE raw 按目标选择设备库（[Issue M194](issues/M194-issue.md)、[PR M194](prs/M194-pr.md)） · FP32 tanh 饱和与近零精度（[Issue U05](issues/U05-issue.md)、[PR U05](prs/U05-pr.md)）

实测顺序　[M194.patch → M174.patch](series/math-reverse.series)　树 `7e8238eb2826`

## TLE raw 按目标选择设备库

按目标选库能恢复链接，但向量 tanh 仍误用余弦。数值正确还需要低精度重载与 tanh 实现修复。

- **Issue**　先分别登记低精度重载、标量 tanh、向量 tanh 和目标库混用 4 份 Issue。
- **PR**　目标选库 PR 和数学函数 PR 可并行提交，顺序不限，两者合用后再验收 raw 数值。

Issue 稿　[TLE raw 晚链接混入两套目标库](issues/M194-issue.md)

PR 稿　[XPU 按当前 XPU 目标筛选 TLE raw 链接库](prs/M194-pr.md)

相关稿件　低精度重载与标量、向量 tanh（[Issue M174](issues/M174-issue.md)、[Issue M192](issues/M192-issue.md)、[Issue M193](issues/M193-issue.md)、[PR M174](prs/M174-pr.md)）

实测顺序　[M174.patch → M194.patch](series/math-raw.series)　树 `7e8238eb2826`

## FP32 tanh 饱和与近零精度

可单独修正 FP32 的溢出和近零误差，低精度数学修复也会改动同一 tanh 实现。

- **Issue**　先报 FP32 tanh 饱和与符号零 Issue。
- **PR**　若分开提交，先提交 FP32 tanh PR，再由低精度重载与向量 tanh PR 补差异，避免重复修改设备库。

Issue 稿　[FP32 tanh 在饱和区返回 NaN，零附近丢失符号或有效位](issues/U05-issue.md)

PR 稿　[Preserve KL3 FP32 tanh saturation, signed zeros and small inputs](prs/U05-pr.md)

相关稿件　低精度重载与标量、向量 tanh（[Issue M174](issues/M174-issue.md)、[Issue M192](issues/M192-issue.md)、[Issue M193](issues/M193-issue.md)、[PR M174](prs/M174-pr.md)）

实测顺序　[U05.patch](series/U05.series)　树 `6806d3065137`

## 多结果归约的尾掩码与空核计数

修正有效计数无需先改前缀扫描。窄块与扫描的完整修复已含这一改动。

- **Issue**　先报宽度 257 被计为 258 的 Issue。
- **PR**　独立处理时提交尾掩码与零计数 PR。若同时处理窄块扫描，后续 PR 只补缺少的改动。

Issue 稿　[尾块 Welford 在有效宽度 257 时误计 258 个样本](issues/M175-issue.md)

PR 稿　[XPU 保留多结果归约的逐元素尾掩码和零计数](prs/M175-pr.md)

相关稿件　窄块写回、周期掩码与前缀扫描（[PR D05](prs/D05-pr.md)、[Issue #1962](updates/D05-issue.md)）

实测顺序　[M175.patch → M175-test.patch](series/M175-with-test.series)　树 `6c93b1bb78a0`

## 窄块写回、周期掩码与前缀扫描

扫描需跳过无效读取，保留周期掩码后还要修正空核计数及循环展开。完整修复已包含这三项。

- **Issue**　先在 Issue #1962 补充越界写入，关联尾块计数和循环展开 Issue。
- **PR**　直接提交窄块写回与扫描 PR。若已合入 #1954 的逐项读保护、尾掩码或循环修复，只提交剩余差异。

Issue 稿　[#1962 补充 #1962 示例运行后的 8×8 窗口外写入](updates/D05-issue.md)

PR 稿　[XPU 限制窄块搬运并在前缀扫描中保留周期性掩码](prs/D05-pr.md)

相关稿件　多结果归约的尾掩码与空核计数（[Issue M175](issues/M175-issue.md)、[PR M175](prs/M175-pr.md)） · 循环展开、索引布局与状态切片（[Issue M103](issues/M103-issue.md)、[Issue M119](issues/M119-issue.md)、[Issue M135](issues/M135-issue.md)、[Issue M140](issues/M140-issue.md)、[Issue M141](issues/M141-issue.md)、[Issue M169](issues/M169-issue.md)、[Issue M31](issues/M31-issue.md)、[Issue M32](issues/M32-issue.md)、[PR loops](prs/loops-pr.md)）

实测顺序　[D05-full.patch](series/D05-single-bundle.series)　树 `0a5a79456906`

## 循环展开、索引布局与状态切片

索引、常量和循环状态必须按同一宽度切片。可独立修复，与窄块扫描的循环展开改动有重叠。

- **Issue**　先分别登记索引布局、常量形状和循环状态相关的 8 份 Issue。
- **PR**　再提交一份循环与索引 PR。若窄块扫描已合入，只提交未覆盖的变换。

Issue 稿　[Welford 展开后的常量形状不一致](issues/M103-issue.md) · [Welford 循环跨区域引用无效值](issues/M119-issue.md) · [二分查找展开后循环状态宽度冲突](issues/M135-issue.md) · [连续归约错误复用共享累加器](issues/M140-issue.md) · [三维 ExpandDims 保留整宽来源](issues/M141-issue.md) · [去掉单元素维度后无法推导布局](issues/M169-issue.md) · [三维 Softmax 单元素索引形状冲突](issues/M31-issue.md) · [循环布尔归约无法使用大分块](issues/M32-issue.md)

PR 稿　[XPU 在布局分配和循环切片时同步索引、初值与循环状态](prs/loops-pr.md)

相关稿件　窄块写回、周期掩码与前缀扫描（[PR D05](prs/D05-pr.md)、[Issue #1962](updates/D05-issue.md)）

实测顺序　[loops.patch](series/loops.series)　树 `8a7060d5b709`

## 解释器向零舍入和 FP64 直接写回

两处错误都在解释器的窄化与写回路径，无需更改设备编译器。

- **Issue**　先分别提交向零舍入失效和 FP64 写回 BF16 二次舍入两份 Issue。
- **PR**　再提交一份解释器舍入与写回 PR。

Issue 稿　[解释器忽略显式向零舍入](issues/M202-issue.md) · [FP64 写回 BF16 时发生二次舍入](issues/M203-issue.md)

PR 稿　[XPU 在解释器写回时保留舍入模式与 FP64 精度](prs/M202-pr.md)

实测顺序　[M202.patch](series/M202.series)　树 `756e1e350d3a`

## MiniLM 掩码双归约的错误候选

修正 SM86 到 KL3 的目标选择才能在基线上进入池化候选。它只解除编译阻塞，不能修复错误计数。

- **Issue**　先登记目标误选 Issue，再提交掩码双归约 Issue。
- **PR**　复现时先用 KL3 目标选择 PR。归约根因未隔离，本轮不提交归约 PR。

Issue 稿　[MiniLM 掩码双归约在 XBLOCK=128 时返回错误分子和计数](issues/M158-issue.md)

相关稿件　SM86 兼容参数的 KL3 目标选择（[Issue U12](issues/U12-issue.md)、[PR U12](prs/U12-pr.md)）

## cluster 路径的 FP32 exp2 底数

指数底数可独立修复。若已合入 BF16 舍入 #1643，需避开同一降层文件的重叠改动。

- **Issue**　先在 Issue #1248 补充底数反例。
- **PR**　再提交 cluster 的 exp2 修复 PR。解包故障另查。

Issue 稿　[#1248 补充 #1248 的 FP32 exp2 底数错误复现](updates/F17-issue.md)

PR 稿　[Preserve base-2 semantics for FP32 exp2 on the XPU cluster path](prs/F17-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[F17.patch](series/F17.series)　树 `5602fe86d1fe`

## SDNN 周期读取和跨行扩宽

周期分段与跨行偏移可以一起修复，无需其他 PR。更换预编译对象后需复核。

- **Issue**　先在 Issue #1458 补充周期读取反例。
- **PR**　再更新 PR #1465，保留取模并同步推进读写偏移。

Issue 稿　[#1458 P800 SDNN 一维读取丢失取模，跨周期后读错数据](updates/F21-issue.md)

PR 稿　[#1465 Preserve wraparound in P800 SDNN rank-1 loads](updates/F21-pr.md)

实测顺序　[F21.patch](series/F21.series)　树 `c18e85d0be4e`

## 广播常量折叠的类型检查

只在常量折叠时校验元素类型，不依赖设备代码改动。

- **Issue**　先在 Issue #1640 补充广播断言和缩减 IR。
- **PR**　再更新 PR #1641，限制广播常量折叠。

Issue 稿　[#1640 广播常量折叠时元素类型不匹配，导致在线 Softmax 编译中止](updates/F22-issue.md)

PR 稿　[#1641 Check element types before folding XPU broadcast constants](updates/F22-pr.md)

实测顺序　[F22.patch](series/F22.series)　树 `ca04c698bd11`

## KL3 向量指数的成组搬运

只改变 FP32 通道搬运方式，不依赖指数数学函数的实现变更。

- **Issue**　先在 Issue #1645 补充通道提取和计时对照。
- **PR**　再更新 PR #1646，改用成组搬运。

Issue 稿　[#1645 KL3 计算 exp 时逐通道提取数据，拖慢 Add + Softmax](updates/N01-issue.md)

PR 稿　[#1646 Reduce lane extracts in KL3 FP32 vector exp](updates/N01-pr.md)

实测顺序　[N01.patch](series/N01.series)　树 `43d1f992e4a6`

## SDNN SiLU 查表和缓存

查表注册、步长缓存键和 FP32 计算可在同一后端修复，无需先改公开 exp2 函数。

- **Issue**　先在 Issue #1651 补充首次编译和数值反例。
- **PR**　再更新 PR #1652，修正 SiLU 查表与精度。

Issue 稿　[#1651 P800 SDNN 缺少 tt.silu 查表函数，SiLU 首次编译失败](updates/U07-issue.md)

PR 稿　[#1652 Fix SDNN SiLU table lookup and wide-input accuracy](updates/U07-pr.md)

相关稿件　公开 FP32 exp2 的正溢出与精度（[Issue U24](issues/U24-issue.md)、[PR U24](prs/U24-pr.md)）

实测顺序　[U07.patch](series/U07.series)　树 `7b4db77db88f`

## 长内核名的缓存与 ELF 文件名

可独立修复。它与 BF16 舍入 #1643 都修改 `triton_xpu.cc`，组合时先合入 #1643，避免补丁上下文冲突。

- **Issue**　先报长内核名触发文件名上限的 Issue。
- **PR**　再提交缩短缓存与 ELF 文件名的 PR。

Issue 稿　[较长的内核入口名使汇编缓存和 ELF 转换报文件名过长](issues/M09-issue.md)

PR 稿　[Bound XPU kernel entry names before ELF conversion](prs/M09-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[M09.patch](series/M09.series)　树 `09285a89a95a`

## Softmax 物理行距与标量写回窗口

可独立修正行首和写回窗口。若 BF16 舍入 #1643 已合入，需适配同一加载与写回文件。

- **Issue**　先报多行 Softmax 写越界的 Issue。
- **PR**　再提交按物理行距读取、按列限制写回的 PR。

Issue 稿　[多行 Softmax 写回越界](issues/M124-issue.md)

PR 稿　[XPU 按物理行距读取 Softmax 输入并限制标量写回窗口](prs/M124-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[M124.patch](series/M124.series)　树 `7c61977a3598`

## 连续 FP32 激活的双缓冲预取

预取优化可独立提交。若 BF16 舍入 #1643 已合入，需适配共用的后端绑定代码。

- **Issue**　先报连续 FP32 sigmoid 的性能 Issue。
- **PR**　再提交带边界检查的双缓冲预取 PR。

Issue 稿　[419 万元素的独立 FP32 sigmoid 比同卡 Torch eager 慢](issues/U19-issue.md)

PR 稿　[XPU 为连续 FP32 激活增加带边界检查的双缓冲路径](prs/U19-pr.md)

相关稿件　BF16 中点舍入、NaN 与共享加载（[Issue #1642](updates/F24-issue.md)、[PR #1643](updates/F24-pr.md)）

实测顺序　[U19.patch](series/U19.series)　树 `d49b4b500871`

## Add + LayerNorm 交换分支回归

PR #1797 已修复分支布局，当前缺少互换分支后的全网格验证。

- **Issue**　沿用 #1797 的问题背景，不新建 Issue。
- **PR**　直接提交覆盖分支互换的测试 PR，并关联 #1797。

PR 稿　[Cover both branch orders in sliced XPU Add + LayerNorm](prs/U09-pr.md)

实测顺序　[U09.patch](series/U09.series)　树 `1c3a3ebc100e`

## XPU 的 TLE DSA 本地指针接口

可复用 XPU 已有的本地内存分配和索引接口，不依赖 Ascend 侧改动。

- **Issue**　Issue #1111 仅作 Ascend 背景，不重复建单或关闭该条目。
- **PR**　直接提交 XPU 本地指针接口 PR。

PR 稿　[Support indexed local pointers in XPU TLE DSA](prs/U16-pr.md)

实测顺序　[U16.patch](series/U16.series)　树 `6fc9a006e88a`

## 公开 FP32 exp2 的正溢出与精度

公开设备函数和 Issue #1248 的 cluster 底数转换走不同路径，两项可独立修复。

- **Issue**　另报公开 exp2 正溢出返回零的 Issue。
- **PR**　再提交设备库 exp2 修复 PR，无需等 cluster 修复。

Issue 稿　[公开 FP32 exp2 的双精度计算拖慢 SiLU，正溢出还会返回 0](issues/U24-issue.md)

PR 稿　[Accelerate KL3 public FP32 exp2 and fix positive overflow](prs/U24-pr.md)

相关稿件　cluster 路径的 FP32 exp2 底数（[PR F17](prs/F17-pr.md)、[Issue #1248](updates/F17-issue.md)）

实测顺序　[U24.patch](series/U24.series)　树 `c666b0e775d3`

## 私有 LM 掩码加载和回填

读取时需同步指针、掩码与回填值的布局，可独立修复。写入谓词与同步复制另行处理。

- **Issue**　先报私有 LM 掩码读取失败 Issue。
- **PR**　再提交加载与回填修复 PR，无需等待写入修复。

Issue 稿　[私有本地内存的掩码读取丢失布局与逐元素选择语义](issues/U26b-issue.md)

PR 稿　[Preserve masks and fallback values on private-LM loads](prs/U26b-pr.md)

相关稿件　私有 LM 掩码写入与同步复制（[Issue U26h](issues/U26h-issue.md)、[PR U26h](prs/U26h-pr.md)）

实测顺序　[U26b.patch](series/U26b.series)　树 `770200154261`

## 短 DMA 复制后的描述符填充

短复制漏填尾部可独立修复。整块复制前排空旧写入解决的是另一条路径。

- **Issue**　先报短 DMA 尾部残留 Issue。
- **PR**　再提交按描述符补零或 NaN 的 PR，无需先合入整块复制屏障。

Issue 稿　[行尾短拷贝留下旧数据，FP16/BF16 行和错误](issues/U26c-issue.md)

PR 稿　[Honor descriptor padding for short cluster GM-to-LM copies](prs/U26c-pr.md)

相关稿件　私有 LM 掩码写入与同步复制（[Issue U26h](issues/U26h-issue.md)、[PR U26h](prs/U26h-pr.md)）

实测顺序　[U26c.patch](series/U26c.series)　树 `e143f8e08aa9`

## 标量 erf 的除法精度与符号零

只改设备库中的标量表达式，无须调整 GELU 调用方。

- **Issue**　先提交“标量 erf 变慢且丢失负零” Issue。
- **PR**　再提交“改用 FP32 常量并保留符号零” PR。

Issue 稿　[标量 FP32 erf 使用软件双精度除法，增加 GELU 等调用的开销](issues/M139-issue.md)

PR 稿　[Keep KL3 scalar erf in FP32 and preserve signed zero](prs/M139-pr.md)

实测顺序　[M139.patch](series/M139.series)　树 `7471501740a6`

## IR 重试与预算下限

重解析和预算下限都由编译入口控制，无需修改降层过程。

- **Issue**　先提交“编译重试复用已改写模块” Issue。
- **PR**　再提交“从原始 IR 重试并限制预算” PR。

Issue 稿　[缓冲预算重试复用已降层模块](issues/M168-issue.md)

PR 稿　[XPU 从原始 IR 重试缓冲预算并守住下限](prs/M168-pr.md)

实测顺序　[M168.patch](series/M168.series)　树 `2dcfbf2e12d2`

## 分析目标的 TableGen 依赖

冷编译依赖核心和 GPU 两类生成头文件。两项可一起声明，无需前置源码修复。

- **Issue**　先提交“分析目标缺生成头文件” Issue。
- **PR**　再提交“补齐 TableGen 构建依赖” PR。

Issue 稿　[XPU 分析目标缺少生成步骤依赖](issues/M189-issue.md)

PR 稿　[XPU 补齐 XPU 分析目标的 TableGen 构建依赖](prs/M189-pr.md)

实测顺序　[M189.patch](series/M189.series)　树 `c5426a1b20a8`

## 短行向量宽度与多行 DMA 保护

仅限制向量宽度仍会写越界，需在同一修复中加逐行 DMA 保护，无须先改加载缓存。

- **Issue**　先提交“短行 Softmax 零宽向量与越界” Issue。
- **PR**　再提交“限制末维向量宽度并保护行尾” PR。

Issue 稿　[短行 Softmax 向量宽度为零，跨行掩码还可能写越有效区域](issues/M197-issue.md)

PR 稿　[XPU 按末维检查向量宽度并保留多行 DMA 的逐行保护](prs/M197-pr.md)

实测顺序　[M197.patch](series/M197.series)　树 `de4e971f98dc`

## 二维短行逐点核的按行分派

只改同宽逐点核的默认分派，不依赖短行 Softmax 的向量与 DMA 修复。

- **Issue**　先提交“短行逐点核列分派越界” Issue。
- **PR**　再提交“二维短行按行分派” PR。

Issue 稿　[短行逐点核分配了过多列核心](issues/M68-issue.md)

PR 稿　[XPU 按行分派二维短行逐点计算](prs/M68-pr.md)

相关稿件　短行向量宽度与多行 DMA 保护（[Issue M197](issues/M197-issue.md)、[PR M197](prs/M197-pr.md)）

实测顺序　[M68.patch](series/M68.series)　树 `6b70eecdf453`

## 在线 Softmax 行索引布局

只需在分块时恢复循环后地址偏移的来源，无需改动归约算术。

- **Issue**　先提交“在线 Softmax 地址布局冲突” Issue。
- **PR**　再提交“从输出指针追踪行索引” PR。

Issue 稿　[在线 Softmax 累计分母后，地址计算的布局验证失败](issues/U08a-issue.md)

PR 稿　[XPU 用输出指针追踪在线 Softmax 循环后的行索引](prs/U08a-pr.md)

实测顺序　[U08a.patch](series/U08a.series)　树 `3bd8a9addb3f`

## SM86 兼容参数的 KL3 目标选择

驱动已能返回真实架构，编译入口可独立修复。它能解除 MiniLM 的编译阻塞，但不修复归约错值。

- **Issue**　先提交“P800 误选 xpu86” Issue。
- **PR**　再提交“兼容参数映射到 KL3” PR。

Issue 稿　[P800 上显式传入 SM86 兼容目标会选择不存在的 xpu86](issues/U12-issue.md)

PR 稿　[Resolve the SM86 compatibility target on an active KL3 XPU](prs/U12-pr.md)

相关稿件　MiniLM 掩码双归约的错误候选（[Issue M158](issues/M158-issue.md)）

实测顺序　[U12.patch](series/U12.series)　树 `6c9bb3697853`

## 教程 LayerNorm 的 FP32 中心化

仅调整教程前向的求和次序，不依赖 XDNN 归约实现。

- **Issue**　先提交“高偏置输入的 LayerNorm 前向超差” Issue。
- **PR**　再提交“教程前向先按行中心化” PR。

Issue 稿　[FP32 LayerNorm 对高偏置输入的前向结果超差](issues/U20-issue.md)

PR 稿　[Center FP32 rows in the LayerNorm forward tutorial](prs/U20-pr.md)

实测顺序　[U20.patch](series/U20.series)　树 `82ea5f44c8c0`

## 轮转缓冲区的指针地址空间

当前轮转缓冲区已携带正确的指针类型，只需生成地址时沿用它，无需改动流水调度。

- **Issue**　先提交“多级流水的指针地址空间错误” Issue。
- **PR**　再提交“保留轮转缓冲区的指针类型” PR。

Issue 稿　[每核 32 字节、三级流水的归约生成错误地址空间的指针](issues/U27a-issue.md)

PR 稿　[Preserve the XPU pipeline buffer address space in GEP lowering](prs/U27a-pr.md)

实测顺序　[U27a.patch](series/U27a.series)　树 `5de3bfa57933`
