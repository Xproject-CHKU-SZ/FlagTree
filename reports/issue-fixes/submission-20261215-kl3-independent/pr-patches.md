# 逐 PR 独立验证

[清单与证据](evidence/pr-verification.csv) · [逐片哈希与依赖](pr-patches.csv) · [配对](evidence/pr-pairs.csv)

下表中的设备套件可包含主机或编译用例。通过数量只在同一套件内计算。每行的验证范围只对应本行补丁，前置部分不另计通过。

## 可提交或更新

| 稿件 | 最小前置 | 本次主机或离线 | 同树 P800 套件 | 判断依据 |
|---|---|---|---|---|
| [D05](prs/D05-pr.md) · [回执](evidence/pr-verification/D05/receipt.json) | 无 | 构建、加载，套件见实卡栏 | expanded 28/28，moments 42/42，neutral 18/18，tile 1/1 | 完整单补丁自含 M175、逐项读与展开修订。只采用 D05Region 的四组测试，跨列叠加结果另计。 |
| [F22](updates/F22-pr.md) · [回执](evidence/pr-verification/F22/receipt.json) | 无 | suite1 离线编译或 IR 1/1 | 无设备项 | 仅验证广播折叠和类型检查，沿用既有 PR #1641。 |
| [M124](prs/M124-pr.md) · [回执](evidence/pr-verification/M124/receipt.json) | 无 | suite3 离线编译或 IR 6/6 | extra 8/8，jina 6/6 | 行距 8/8 和 Jina 算子 6/6，Jina 的 9 份输入按 sources.zip 原始哈希核对。 |
| [M128](prs/M128-pr.md) · [回执](evidence/pr-verification/M128/receipt.json) | 无 | 构建、加载，套件见实卡栏 | R128 221/221，pr1720 12/12 | 采用 R128 221 项与 pr1720 12 项，覆盖 M129 和 M156。不叠加上游补丁。 |
| [M168](prs/M168-pr.md) · [回执](evidence/pr-verification/M168/receipt.json) | 无 | suite2 离线编译或 IR 8/8 | 无设备项 | 仅验证 IR 重试、预算下限与诊断，无设备入口。 |
| [M189](prs/M189-pr.md) · [回执](evidence/pr-verification/M189/receipt.json) | 无 | Ninja 图前后核对，分析目标冷编译 10 个对象并链接 | 无设备项 | 修正冷构建依赖后独立验证 Ninja 图、冷分析目标、完整链接和库加载。无设备改动。 |
| [M197](prs/M197-pr.md) · [回执](evidence/pr-verification/M197/receipt.json) | 无 | suite3 离线编译或 IR 42/42 | rowguard 42/42，short 30/30，rowtrace 1/1 | 新组编译和数值各 21 项。旧组编译 21 项、数值 9 项。跟踪 1 项含 6 组，重叠编译项分列。 |
| [U16](prs/U16-pr.md) · [回执](evidence/pr-verification/U16/receipt.json) | 无 | suite2 离线编译或 IR 23/23 | U16 42/42 | 42 项套件含 23 项接口或编译检查及 19 项设备读写。 |

## 暂缓提交

| 稿件 | 最小前置 | 本次主机或离线 | 同树 P800 套件 | 判断依据 |
|---|---|---|---|---|
| [D03](review/D03-pr.md) · [回执](evidence/pr-verification/D03/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待 callable grid 缓存、真实发射及性能。U33 包含同类改动，避免重复提交。 |
| [F17](review/F17-pr.md) · [回执](evidence/pr-verification/F17/receipt.json) | 无 | 离线探针 2/2 | 缺可采信完整套件 | 待 FP32 exp2 的底数、宽块和边界回归。 |
| [F21](review/F21-pr.md) · [回执](evidence/pr-verification/F21/receipt.json) | 无 | suite3 离线编译或 IR 129/129 | 缺可采信完整套件 | 129 项离线降级检查已通过，待跨界回绕与设备读写。 |
| [F24](review/F24-pr.md) · [回执](evidence/pr-verification/F24/receipt.json) | 无 | suite3 离线编译或 IR 2/2 | 缺可采信完整套件 | 待 BF16 舍入和 NaN 数值回归。 |
| [M09](review/M09-pr.md) · [回执](evidence/pr-verification/M09/receipt.json) | 无 | 离线探针 3/3 | 缺可采信完整套件 | 长入口离线生成 3/3，待实际加载和发射。 |
| [M139](review/M139-pr.md) · [回执](evidence/pr-verification/M139/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待标量 erf 逐点精度与符号位。 |
| [M174](review/M174-pr.md) · [回执](evidence/pr-verification/M174/receipt.json) | 无 | suite3 离线编译或 IR 6/6 | tanh 8/8 | 同树 tanh 8/8。raw 路径仅有组合通过记录，需补独立设备对照。 |
| [M175](review/M175-pr.md) · [回执](evidence/pr-verification/M175/receipt.json) | 无 | 离线探针 6/6 | 缺可采信完整套件 | 旧 M175-alone 未含最终测试补丁。须按两片顺序复测多结果尾掩码与零计数。 |
| [M188](review/M188-pr.md) · [回执](evidence/pr-verification/M188/receipt.json) | 无 | 主机配置及复制 7/7，离线探针 1/1 | 缺可采信完整套件 | 复制及 ABI 正反例 7/7。P72 组合的整数 DMA 不能替代本 PR 的加载与读写。 |
| [M194](review/M194-pr.md) · [回执](evidence/pr-verification/M194/receipt.json) | 无 | 离线探针 3/3 | raw 0/3 | 同树 raw 0/3，生成普通内核二进制不足以证明 raw 链接和执行。修正后须重测三种精度。 |
| [M198](review/M198-pr.md) · [回执](evidence/pr-verification/M198/receipt.json) | 无 | cse1 离线编译或 IR 78/78，suite2 离线编译或 IR 12/12 | 缺可采信完整套件 | 基线缓存变换 20/78。独立补丁和最终 row-values 组合各为变换 78/78、二进制生成 12/12。历史单改缓存读写 0/12，旧组合 12/12。缺最终独立版及新组合的实卡读写。 |
| [M202](review/M202-pr.md) · [回执](evidence/pr-verification/M202/receipt.json) | 无 | suite1 解释器 21/21 | 缺可采信完整套件 | 解释器 21/21 只覆盖主机。按数值门槛保留设备写回及舍入对照。 |
| [M68](review/M68-pr.md) · [回执](evidence/pr-verification/M68/receipt.json) | 无 | suite3 离线编译或 IR 25/25 | 缺可采信完整套件 | 25 项分工与编译检查未覆盖设备越界保护区。 |
| [N01](review/N01-pr.md) · [回执](evidence/pr-verification/N01/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待向量 exp 数值和同条件耗时。 |
| [U05](review/U05-pr.md) · [回执](evidence/pr-verification/U05/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待独立 tanh 饱和、符号零及非有限值。 |
| [U07](review/U07-pr.md) · [回执](evidence/pr-verification/U07/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待 SDNN SiLU 查表、宽输入数值与性能。 |
| [U08a](review/U08a-pr.md) · [回执](evidence/pr-verification/U08a/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | Anchor08 补丁哈希不符。待在线 Softmax 行索引设备回归。 |
| [U09](review/U09-pr.md) · [回执](evidence/pr-verification/U09/receipt.json) | 无 | 离线探针 6/6 | 缺可采信完整套件 | 旧 6/6 使用裸基线运行树，未满足打补丁后独立运行树条件。待两种分支顺序数值。 |
| [U12](review/U12-pr.md) · [回执](evidence/pr-verification/U12/receipt.json) | 无 | 离线探针 2/2 | 缺可采信完整套件 | 显式目标编译和 MiniLM 输出不能覆盖默认后端选路，待 SM86 兼容参数实机验证。 |
| [U13](review/U13-pr.md) · [回执](evidence/pr-verification/U13/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待核内描述符构造与实际复制。 |
| [U14](review/U14-pr.md) · [回执](evidence/pr-verification/U14/receipt.json) | U13.patch | 离线探针 4/4，suite1 离线编译或 IR 11/11 | 缺可采信完整套件 | 先应用 U13，待 BF16 全局输入输出、描述符边界和数值。 |
| [U19](review/U19-pr.md) · [回执](evidence/pr-verification/U19/receipt.json) | 无 | 离线探针 5/5 | 缺可采信完整套件 | Dense19 补丁和位码不完全一致。待激活边界、数值与计时。 |
| [U20](review/U20-pr.md) · [回执](evidence/pr-verification/U20/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待教程前向中心化、统计量及输出的独立设备对照。 |
| [U24](review/U24-pr.md) · [回执](evidence/pr-verification/U24/receipt.json) | 无 | 离线探针 1/1 | 缺可采信完整套件 | 待公开 exp2 的边界、正无穷、数值及性能。 |
| [U26b](review/U26b-pr.md) · [回执](evidence/pr-verification/U26b/receipt.json) | 无 | 离线探针 2/2 | 缺可采信完整套件 | 待私有 LM 掩码加载、回填值和保护区。 |
| [U26c](review/U26c-pr.md) · [回执](evidence/pr-verification/U26c/receipt.json) | 无 | 离线探针 2/2 | 缺可采信完整套件 | 待短簇复制的填充与行和数值。 |
| [U26e](review/U26e-pr.md) · [回执](evidence/pr-verification/U26e/receipt.json) | 无 | 离线探针 2/2，suite1 离线编译或 IR 6/6 | 缺可采信完整套件 | 待按轴归约逐列数值与边界。 |
| [U26h](review/U26h-pr.md) · [回执](evidence/pr-verification/U26h/receipt.json) | 无 | guardstore 离线编译或 IR 12/12 | 缺可采信完整套件 | 原版掩码写零 6/6 编译失败，候选编译 12/12。待逐行结果、假谓词保持和保护区实卡验证。 |
| [U27a](review/U27a-pr.md) · [回执](evidence/pr-verification/U27a/receipt.json) | 无 | 离线探针 6/6 | 缺可采信完整套件 | 待流水线各阶段地址空间与行和数值。 |
| [U33](review/U33-pr.md) · [回执](evidence/pr-verification/U33/receipt.json) | 无 | suite1 主机 JIT 44/44 | launch 98/98 | 原发射回执 98/98，输入和 launcher 对应，但现版驱动生成的执行正文哈希与旧请求不同。需找回原正文或重测。独立 sign 2/12 另归 U37。 |
| [U37](review/U37-pr.md) · [回执](evidence/pr-verification/U37/receipt.json) | U33.patch | 离线探针 4/4 | 缺可采信完整套件 | KeySign 整体补丁哈希不等于分片。按 U33 → U37 复测正负零及类型。 |
| [U38](review/U38-pr.md) · [回执](evidence/pr-verification/U38/receipt.json) | F24.patch → rounding-after-1643.patch | 离线探针 6/6 | 缺可采信完整套件 | 待描述符展开后的真实发射与写回。 |
| [loops](review/loops-pr.md) · [回执](evidence/pr-verification/loops/receipt.json) | 无 | suite3 离线编译或 IR 24/24 | loops 21/21，pool 16/16 | 同树 loops 和 pool 已核取。无 reshape 的 plainpool 仅有组合记录，待独立设备回归。 |
| [rounding](review/rounding-pr.md) · [回执](evidence/pr-verification/rounding/receipt.json) | F24.patch | suite3 离线编译或 IR 3/3 | 缺可采信完整套件 | 待 BF16 位型、行选择和掩码统计的设备结果。 |
| [sdnn](review/sdnn-pr.md) · [回执](evidence/pr-verification/sdnn/receipt.json) | 无 | suite3 离线编译或 IR 34/36 | 缺可采信完整套件 | 本次 34/36，BF16 行契约 3×1 和 3×16 失败。旧 affine 30/45，位码不匹配。修正后须复测行缓冲、事件与整数 DMA。 |
| [words](review/words-pr.md) · [回执](evidence/pr-verification/words/receipt.json) | F24.patch → rounding-after-1643.patch → U38-after-rounding.patch | suite3 离线编译或 IR 6/6 | 缺可采信完整套件 | 待按前置顺序验证取负、位型与掩码的设备结果。 |

## 厂商目标

[F28](vendor/F28-pr.md) 仅供 XDNN 维护者讨论，未修改厂商实现。单列于验证表，不计入 44 个 FlagTree 候选。

## 前置与替代路径

U14 需要 U13 将核内描述符降级。U37 先使用 U33 区分缓存键，再独立核对常量生成。rounding、U38 和 words 使用按 F24 逐层适配的分片。M175 的实现与测试同属一个 PR。D05-full 是单份自包含补丁，重复应用 M175 或 #1954 会引入重叠。M198 的设备对照另用 row-values，独立候选仍只应用 M198.patch。
