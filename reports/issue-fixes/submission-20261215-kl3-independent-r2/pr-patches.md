# 逐 PR 官方基线验证

[逐 PR 清单](evidence/pr-verification.csv) · [补丁指纹](pr-patches.csv) · [实卡原件索引](evidence/closeout/matches.json) · [M198 最小前置](M198.md)

设备栏为测试机套件，其中可能含编译检查。性能、正确性和任务分数分别判读。不同套件的计数不相加。前置列链接到前置 PR 自身的测试，所有序列按声明顺序应用。

## 本次补齐的 27 份

| 稿件及回执 | 前置 PR 自身验证 | 本 PR 主机或编译 | 本 PR 测试机套件 | 结论 |
|---|---|---|---|---|
| [D03](prs/D03-pr.md) · [回执](evidence/pr-verification/D03/receipt.json) | 无 | 离线探针 1/1 | device 6/6，timing 1/1，patch 1/1 | 网格回归 6/6，8 次预热缓存均为 1 项，25 次含主机同步的发射中位 37.77 µs。与 U33 内容重叠，提交时择一。 补丁内新增的回调复用测试也通过。 |
| [F17](prs/F17-pr.md) · [回执](evidence/pr-verification/F17/receipt.json) | 无 | 离线探针 2/2 | device 2/2，origin 1/1 | 两档块宽 2/2，另核原始 8192 元素底数样例通过。 |
| [F21](updates/F21-pr.md) · [回执](evidence/pr-verification/F21/receipt.json) | 无 | suite3 离线编译或 IR 129/129 | device 102/102 | 离线降级 129/129，设备周期回绕、跨界扩宽与读写保护 102/102。 |
| [F24](updates/F24-pr.md) · [回执](evidence/pr-verification/F24/receipt.json) | 无 | suite3 离线编译或 IR 2/2 | device 57/57 | BF16 舍入、NaN 边界、SDNN 转换及共享加载 57/57。 |
| [M09](prs/M09-pr.md) · [回执](evidence/pr-verification/M09/receipt.json) | 无 | 离线探针 3/3 | device 1/1 | 长度 12、228、287 的入口均加载并发射，输出差异 0。 |
| [M139](prs/M139-pr.md) · [回执](evidence/pr-verification/M139/receipt.json) | 无 | 离线探针 1/1 | device 1/1，paired 1/1 | 标量 erf 逐点和符号位通过。配对 20 轮，中位 298.968 → 257.145 µs，候选对 CPU FP64 最大绝对差 4.49e−7。 |
| [M175](prs/M175-pr.md) · [回执](evidence/pr-verification/M175/receipt.json) | 无 | 离线探针 6/6 | device 60/60 | 实现和测试两片均在树内。初次缺 test_mixed，未收集用例。补齐附件后归约 42/42、空核 18/18。 |
| [M202](prs/M202-pr.md) · [回执](evidence/pr-verification/M202/receipt.json) | 无 | suite1 解释器 21/21 | 解释器实卡存储 fp64bytes 2/2，解释器实卡存储 device 2/4 | 主机解释器 21/21。实卡存储 FP32 源 2/2。直接上传 FP64 会转成 FP32，两项在输入断言中止。按字节上传并还原 FP64 视图后输入逐位一致，缺失两项写回 2/2。算术由解释器执行。 |
| [M68](prs/M68-pr.md) · [回执](evidence/pr-verification/M68/receipt.json) | 无 | suite3 离线编译或 IR 25/25 | device 25/25 | 编译与分工 25/25，实卡短行、类型转换和输入输出保护区 25/25。 |
| [N01](updates/N01-pr.md) · [回执](evidence/pr-verification/N01/receipt.json) | 无 | 离线探针 1/1 | device 2/2，timing 1/1 | 向量 exp 回归 2/2，另有 5 项数值检查和指令计数通过。图回放融合核中位 113.39 µs，同轮 eager 77.46 µs。 |
| [U05](prs/U05-pr.md) · [回执](evidence/pr-verification/U05/receipt.json) | 无 | 离线探针 1/1 | device 4/4 | 独立 tanh 饱和、非有限值和符号零回归 4/4。 |
| [U07](updates/U07-pr.md) · [回执](evidence/pr-verification/U07/receipt.json) | 无 | 离线探针 1/1 | device 35/35，timing 1/1 | 激活、查表及缓存回归 35/35。65,536 项对照最大绝对差 1.97e−5，20 次设备计时中位 21.37 µs。 |
| [U08a](prs/U08a-pr.md) · [回执](evidence/pr-verification/U08a/receipt.json) | 无 | 离线探针 1/1 | device 1/1 | 原始 IR 通过，二维在线 Softmax 分母与 CPU FP64 对照超差 0 项。 |
| [U09](prs/U09-pr.md) · [回执](evidence/pr-verification/U09/receipt.json) | 无 | 离线探针 6/6 | device 6/6 | 补丁树上两种分支顺序及三组原图共 6/6。未采用裸基线回执。 |
| [U12](prs/U12-pr.md) · [回执](evidence/pr-verification/U12/receipt.json) | 无 | 离线探针 2/2 | device 1/1 | SM86 兼容参数和默认目标均解析为 KL3，两路实际发射输出均为 561。 |
| [U13](prs/U13-pr.md) · [回执](evidence/pr-verification/U13/receipt.json) | 无 | 离线探针 1/1 | device 1/1 | 核内描述符带行距及列偏移的 BF16 复制和哨兵检查通过。 |
| [U14](prs/U14-pr.md) · [回执](evidence/pr-verification/U14/receipt.json) | [U13 通过](evidence/pr-verification/U13/receipt.json) | 离线探针 4/4，suite1 离线编译或 IR 11/11 | device 8/8 | U13 之后的 BF16 全局 I/O 与描述符边界 8/8。前置复制另列。 |
| [U19](prs/U19-pr.md) · [回执](evidence/pr-verification/U19/receipt.json) | 无 | 离线探针 5/5 | device 43/43，timing 1/1 | 激活边界 43/43。419 万元素最大绝对差 0。16 次中位核 81.43 µs、eager 70.50 µs，仍慢于 eager。 |
| [U20](prs/U20-pr.md) · [回执](evidence/pr-verification/U20/receipt.json) | 无 | 离线探针 1/1 | device 1/1 | 同一运行库分别抽取原教程和候选前向。恒等仿射超差 191 → 0，随机仿射 0 → 0。参照为 CPU FP64。 |
| [U24](prs/U24-pr.md) · [回执](evidence/pr-verification/U24/receipt.json) | 无 | 离线探针 1/1 | device 1/1，paired 1/1 | 公开 exp2 边界与溢出通过。同进程仅换位码，SiLU 20 轮中位 15.545 → 0.795 ms。 |
| [U26b](prs/U26b-pr.md) · [回执](evidence/pr-verification/U26b/receipt.json) | 无 | 离线探针 2/2 | device 13/13 | 私有 LM 掩码加载、回填和原行和回归 13/13。 |
| [U26c](prs/U26c-pr.md) · [回执](evidence/pr-verification/U26c/receipt.json) | 无 | 离线探针 2/2 | device 29/29，large 1/1 | 短簇复制与填充 29/29。原大输入 FP16、BF16 均为 0 错行。 |
| [U26e](prs/U26e-pr.md) · [回执](evidence/pr-verification/U26e/receipt.json) | 无 | 离线探针 2/2，suite1 离线编译或 IR 6/6 | device 138/138 | 普通与 TLE 按轴归约 138/138，另有 6 项缓存编译检查。 |
| [U27a](prs/U27a-pr.md) · [回执](evidence/pr-verification/U27a/receipt.json) | 无 | 离线探针 6/6 | device 1/1 | 列宽 8、16 各测 1 至 3 级流水线，6 组均无错行。 |
| [U33](prs/U33-pr.md) · [回执](evidence/pr-verification/U33/receipt.json) | 无 | suite1 主机 JIT 44/44 | launch 98/98 | 主机 JIT 44/44。新发射 98/98，实际正文、启动器、两份输入和加载库均与请求匹配，前后自检 2080。旧正文不符的记录排除。正负零常量另见 U37。 |
| [U37](prs/U37-pr.md) · [回执](evidence/pr-verification/U37/receipt.json) | [U33 通过](evidence/pr-verification/U33/receipt.json) | 离线探针 4/4 | device 12/12 | 按 U33 → U37 验证缓存键区分后的正负零和类型，12/12。只计 U37 自身用例。 |
| [loops](prs/loops-pr.md) · [回执](evidence/pr-verification/loops/receipt.json) | 无 | suite3 离线编译或 IR 24/24 | loops 21/21，pool 16/16，plainpool 16/16 | 沿用同树循环 21/21、池化 16/16，新增无 reshape 池化 16/16。 |

## 待复核的 9 份

| 稿件及回执 | 前置 PR 自身验证 | 本 PR 主机或编译 | 本 PR 测试机套件 | 结论 |
|---|---|---|---|---|
| [M174](review/M174-pr.md) · [回执](evidence/pr-verification/M174/receipt.json) | 无 | suite3 离线编译或 IR 6/6 | tanh 8/8，raw 0/3 | 同树常规 tanh 8/8，raw 0/3。LLVM 19.1.7 读取 LLVM 22.1.8 的 xpu3s 位码报 Unknown attribute kind (102)，未进入数值验证。 |
| [M188](review/M188-pr.md) · [回执](evidence/pr-verification/M188/receipt.json) | 无 | 主机配置及复制 7/7，离线探针 1/1，INT64 离线 0/3 | 全套中断，int32 11/11，narrow 33/33 | 主机配置及 ABI 7/7。原全套进程提前退出，缺完整回执。未重复最初四项，另核 INT32 11/11、其余窄整数 33/33。三类涉及 INT64 的同树离线探针均报 Unsupported dma dst data type，缺完整 84 项实卡结果。 |
| [M194](review/M194-pr.md) · [回执](evidence/pr-verification/M194/receipt.json) | 无 | 离线探针 3/3 | raw 0/3 | 独立 raw 三种精度均能链接，逐位数值检查 0/3。缺同树通过的数学结果，叠加 M174 的旧结果单列。 |
| [M198](review/M198-pr.md) · [回执](evidence/pr-verification/M198/receipt.json) | [M128 对照](M198.md) | cse1 离线编译或 IR 78/78，suite2 离线编译或 IR 12/12 | values 0/12 | 单补丁缓存变换 78/78、二进制生成 12/12，实卡读写 0/12。单用 M128 变换 20/78、读写 3/12。最小通过顺序 M128 → M198 和最终 row-values 四补丁各为 78/78、12/12、12/12。单补丁仍失败，PR 暂缓。 |
| [U26h](review/U26h-pr.md) · [回执](evidence/pr-verification/U26h/receipt.json) | 无 | guardstore 离线编译或 IR 12/12 | device 4/12 | 编译 12/12，实卡 4/12。仅宽 128 通过，256 和 512 在 FP16、BF16 的 select 与 store 各失败，仍需修正逐行输出并核对保护区。 |
| [U38](review/U38-pr.md) · [回执](evidence/pr-verification/U38/receipt.json) | [F24 通过](evidence/pr-verification/F24/receipt.json)、[rounding 待复核](evidence/pr-verification/rounding/receipt.json) | 离线探针 6/6 | device 40/40 | 声明树的主机描述符展开、真实发射、嵌套参数与写回 40/40。 前置 rounding 仅 60/108，自身通过，依赖未通过，暂缓提交。 |
| [rounding](review/rounding-pr.md) · [回执](evidence/pr-verification/rounding/receipt.json) | [F24 通过](evidence/pr-verification/F24/receipt.json) | suite3 离线编译或 IR 3/3 | device 60/108 | F24 前置通过。自身实卡环境套件 60/108，填充 0/12、掩码统计 18/54、反转谓词编译 42/42，另有行保护二进制 3/3。 |
| [sdnn](review/sdnn-pr.md) · [回执](evidence/pr-verification/sdnn/receipt.json) | 无 | suite3 离线编译或 IR 34/36 | U06 1/1，U29c 1/1，affine 27/27，integer 84/84 | U06、U29c 实卡对照通过，仿射行 27/27、整数 DMA 84/84。独立编译 34/36，BF16 3×1 与 3×16 行契约仍失败。 |
| [words](review/words-pr.md) · [回执](evidence/pr-verification/words/receipt.json) | [F24 通过](evidence/pr-verification/F24/receipt.json)、[rounding 待复核](evidence/pr-verification/rounding/receipt.json)、[U38 待复核](evidence/pr-verification/U38/receipt.json) | suite3 离线编译或 IR 6/6 | device 24/24，extra 18/30 | 取负位型 24/24、指数范围 18/18，补丁自带正负零常量 0/12，JIT 缓存键混用正负零。F24 后的 rounding 仍有失败。 |

## 沿用的 8 份

| 稿件及回执 | 前置 PR 自身验证 | 本 PR 主机或编译 | 本 PR 测试机套件 | 结论 |
|---|---|---|---|---|
| [D05](prs/D05-pr.md) · [回执](evidence/pr-verification/D05/receipt.json) | 无 | 构建、加载，套件见实卡栏 | expanded 28/28，moments 42/42，neutral 18/18，tile 1/1 | 完整单补丁自含 M175、逐项读与展开修订。只采用 D05Region 的四组测试，跨列叠加结果另计。 |
| [F22](updates/F22-pr.md) · [回执](evidence/pr-verification/F22/receipt.json) | 无 | suite1 离线编译或 IR 1/1 | 无设备项 | 仅验证广播折叠和类型检查，沿用既有 PR #1641。 |
| [M124](prs/M124-pr.md) · [回执](evidence/pr-verification/M124/receipt.json) | 无 | suite3 离线编译或 IR 6/6 | extra 8/8，jina 6/6 | 行距 8/8 和 Jina 算子 6/6，Jina 的 9 份输入按 sources.zip 原始哈希核对。 |
| [M128](prs/M128-pr.md) · [回执](evidence/pr-verification/M128/receipt.json) | 无 | 构建、加载，套件见实卡栏 | R128 221/221，pr1720 12/12 | 采用 R128 221 项与 pr1720 12 项，覆盖 M129 和 M156。不叠加上游补丁。 |
| [M168](prs/M168-pr.md) · [回执](evidence/pr-verification/M168/receipt.json) | 无 | suite2 离线编译或 IR 8/8 | 无设备项 | 仅验证 IR 重试、预算下限与诊断，无设备入口。 |
| [M189](prs/M189-pr.md) · [回执](evidence/pr-verification/M189/receipt.json) | 无 | Ninja 图前后核对，分析目标冷编译 10 个对象并链接 | 无设备项 | 修正冷构建依赖后独立验证 Ninja 图、冷分析目标、完整链接和库加载。无设备改动。 |
| [M197](prs/M197-pr.md) · [回执](evidence/pr-verification/M197/receipt.json) | 无 | suite3 离线编译或 IR 42/42 | rowguard 42/42，short 30/30，rowtrace 1/1 | 新组编译和数值各 21 项。旧组编译 21 项、数值 9 项。跟踪 1 项含 6 组，重叠编译项分列。 |
| [U16](prs/U16-pr.md) · [回执](evidence/pr-verification/U16/receipt.json) | 无 | suite2 离线编译或 IR 23/23 | U16 42/42 | 42 项套件含 23 项接口或编译检查及 19 项设备读写。 |

[XDNN F28](vendor/F28-pr.md) 为厂商原型，单列。
