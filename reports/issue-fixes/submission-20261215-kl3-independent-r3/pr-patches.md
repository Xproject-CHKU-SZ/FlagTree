# 逐 PR 官方基线验收

[九份依赖结论](dependencies.md) · [完整清单](evidence/pr-verification.csv) · [顺序与指纹](pr-patches.csv)

| PR 与原件 | 状态 | 最小前置 | 本片结果 | 组合与边界 |
|---|---|---|---|---|
| [M174](prs/M174-pr.md) · [回执](evidence/dependencies/claims/M174/receipt.json) | 通过 | 可单独应用，raw 需配套 M194 | 补齐数学重载和 tanh 实现。单用离线 6/6、常规 tanh 8/8，raw 0/3 停在链接。 | M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 |
| [M188](prs/M188-pr.md) · [回执](evidence/dependencies/claims/M188/receipt.json) | 通过 | 最短为独立行片 U06-U29c，已有 F24 则用 rows-after-1643 | M188 修复对象复制并检查 ABI。单片主机 7/7，三类 INT64 离线探针失败。 | 两片与指定三片 0065cddfc93f 各自复制 3/3、ABI 正反例 4/4、整数 84/84。 |
| [M194](prs/M194-pr.md) · [回执](evidence/dependencies/claims/M194/receipt.json) | 通过 | 可单独应用，raw 需配套 M174 | 按当前目标筛选链接库，单用三种精度均执行，数值 0/3。 | M174 与 M194 分别覆盖数学实现和目标选库，无强制合入先后。正反顺序同树 7e8238eb2826，合用 raw 三种精度逐位 3/3。 |
| [M198](prs/M198-pr.md) · [回执](evidence/dependencies/claims/M198/receipt.json) | 通过 | 先合入 M128 | M198 区分掩码和回填，单片变换 78/78、二进制 12/12、读写 0/12。 | 两片变换 78/78、二进制 12/12、实卡读写 12/12。最终四片读写同为 12/12。 |
| [U26h](prs/U26h-pr.md) · [回执](evidence/dependencies/claims/U26h/receipt.json) | 通过 | 先取 U26e 的 LM 64 字节对齐，已有完整 U26e 则跳过对齐片 | U26h 转换写谓词并逐元素保护，单片编译 12/12、实卡 4/12。R3 增补 U26i，保持按列选择的 BF16 通道顺序，同步复制前排空私有 LM 写入。 | 编译 12/12。实卡原用例 12/12、行诊断 20/20、尾部边界 24/24。另有连续换输入 8/8 组，每组 20 次。输入与保护区均正确。 |
| [U38](prs/U38-pr.md) · [回执](evidence/dependencies/claims/U38/receipt.json) | 通过 | 只需 F24 | U38 独立应用缺上下文。在 F24 上展开描述符并同步发射与写回。 | 边界 12/12、单行复制 12/12、嵌套实参 16/16，合计 40/40。 |
| [rounding](prs/rounding-pr.md) · [回执](evidence/dependencies/claims/rounding/receipt.json) | 通过 | F24，统计需 rows-after-1643，负零需 U33 与 U37 | 修订 BF16 填充和常量转换、反转谓词及掩码统计。只加 F24 时统计 18/54、填充 0/12、谓词 42/42。 | 同树统计 54/54、填充 12/12、常量 12/12、反转谓词 42/42、行保护 3/3。共 123/123，含 45 项编译。 |
| [sdnn](prs/sdnn-pr.md) · [回执](evidence/dependencies/claims/sdnn/receipt.json) | 通过 | 完整行契约需 F24 | 行修订负责匹配 xpu3s 位码、行布局、事件同步及拆分 64 位搬运。单用行契约 22/24，缺 BF16 模式 3 的 1 行与 16 行。 | 行契约 24/24、事件 12/12、两项 BF16 数值与保护区 2/2、仿射 27/27、整数 84/84。U06、U29c 对照均通过。 |
| [words](prs/words-pr.md) · [回执](evidence/dependencies/claims/words/receipt.json) | 通过 | F24 → U38-after-rounding，正负零另需 jit-after-typed | words 保留等宽位载荷、取负符号并含 U37 常量构造，缺少区分正负零的缓存键。 | 位重解释编译 6/6、实卡逐位与保护区 6/6、取负 24/24、指数范围 18/18、正负零 12/12。共 66/66。 |
| [D03](prs/D03-pr.md) · [回执](evidence/pr-verification/D03/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 6/6，timing 1/1，patch 1/1 | device 6/6，timing 1/1，patch 1/1 |
| [D05](prs/D05-pr.md) · [回执](evidence/pr-verification/D05/receipt.json) | 通过 | 无 | 构建、加载，套件见实卡栏 · expanded 28/28，moments 42/42，neutral 18/18，tile 1/1 | expanded 28/28，moments 42/42，neutral 18/18，tile 1/1 |
| [F17](prs/F17-pr.md) · [回执](evidence/pr-verification/F17/receipt.json) | 通过 | 无 | 离线探针 2/2 · device 2/2，origin 1/1 | device 2/2，origin 1/1 |
| [F21](updates/F21-pr.md) · [回执](evidence/pr-verification/F21/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 129/129 · device 102/102 | device 102/102 |
| [F22](updates/F22-pr.md) · [回执](evidence/pr-verification/F22/receipt.json) | 通过 | 无 | suite1 离线编译或 IR 1/1 · 无设备项 | 无设备项 |
| [F24](updates/F24-pr.md) · [回执](evidence/pr-verification/F24/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 2/2 · device 57/57 | device 57/57 |
| [F28](vendor/F28-pr.md) · [回执](evidence/F28.json) | 厂商提案 | 无 | 无 FlagTree 补丁，无厂商实现验证，原型与原生对照分列。 | — |
| [M09](prs/M09-pr.md) · [回执](evidence/pr-verification/M09/receipt.json) | 通过 | 无 | 离线探针 3/3 · device 1/1 | device 1/1 |
| [M124](prs/M124-pr.md) · [回执](evidence/pr-verification/M124/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 6/6 · extra 8/8，jina 6/6 | extra 8/8，jina 6/6 |
| [M128](prs/M128-pr.md) · [回执](evidence/pr-verification/M128/receipt.json) | 通过 | 无 | 构建、加载，套件见实卡栏 · R128 221/221，pr1720 12/12 | R128 221/221，pr1720 12/12 |
| [M139](prs/M139-pr.md) · [回执](evidence/pr-verification/M139/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 1/1，paired 1/1 | device 1/1，paired 1/1 |
| [M168](prs/M168-pr.md) · [回执](evidence/pr-verification/M168/receipt.json) | 通过 | 无 | suite2 离线编译或 IR 8/8 · 无设备项 | 无设备项 |
| [M175](prs/M175-pr.md) · [回执](evidence/pr-verification/M175/receipt.json) | 通过 | 无 | 离线探针 6/6 · device 60/60 | device 60/60 |
| [M189](prs/M189-pr.md) · [回执](evidence/pr-verification/M189/receipt.json) | 通过 | 无 | Ninja 图前后核对，分析目标冷编译 10 个对象并链接 · 无设备项 | 无设备项 |
| [M197](prs/M197-pr.md) · [回执](evidence/pr-verification/M197/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 42/42 · rowguard 42/42，short 30/30，rowtrace 1/1 | rowguard 42/42，short 30/30，rowtrace 1/1 |
| [M202](prs/M202-pr.md) · [回执](evidence/pr-verification/M202/receipt.json) | 通过 | 无 | suite1 解释器 21/21 · 解释器实卡存储 fp64bytes 2/2，解释器实卡存储 device 2/4 | 解释器实卡存储 fp64bytes 2/2，解释器实卡存储 device 2/4 |
| [M68](prs/M68-pr.md) · [回执](evidence/pr-verification/M68/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 25/25 · device 25/25 | device 25/25 |
| [N01](updates/N01-pr.md) · [回执](evidence/pr-verification/N01/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 2/2，timing 1/1 | device 2/2，timing 1/1 |
| [U05](prs/U05-pr.md) · [回执](evidence/pr-verification/U05/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 4/4 | device 4/4 |
| [U07](updates/U07-pr.md) · [回执](evidence/pr-verification/U07/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 35/35，timing 1/1 | device 35/35，timing 1/1 |
| [U08a](prs/U08a-pr.md) · [回执](evidence/pr-verification/U08a/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 1/1 | device 1/1 |
| [U09](prs/U09-pr.md) · [回执](evidence/pr-verification/U09/receipt.json) | 通过 | 无 | 离线探针 6/6 · device 6/6 | device 6/6 |
| [U12](prs/U12-pr.md) · [回执](evidence/pr-verification/U12/receipt.json) | 通过 | 无 | 离线探针 2/2 · device 1/1 | device 1/1 |
| [U13](prs/U13-pr.md) · [回执](evidence/pr-verification/U13/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 1/1 | device 1/1 |
| [U14](prs/U14-pr.md) · [回执](evidence/pr-verification/U14/receipt.json) | 通过 | U13.patch | 离线探针 4/4，suite1 离线编译或 IR 11/11 · device 8/8 | device 8/8 |
| [U16](prs/U16-pr.md) · [回执](evidence/pr-verification/U16/receipt.json) | 通过 | 无 | suite2 离线编译或 IR 23/23 · U16 42/42 | U16 42/42 |
| [U19](prs/U19-pr.md) · [回执](evidence/pr-verification/U19/receipt.json) | 通过 | 无 | 离线探针 5/5 · device 43/43，timing 1/1 | device 43/43，timing 1/1 |
| [U20](prs/U20-pr.md) · [回执](evidence/pr-verification/U20/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 1/1 | device 1/1 |
| [U24](prs/U24-pr.md) · [回执](evidence/pr-verification/U24/receipt.json) | 通过 | 无 | 离线探针 1/1 · device 1/1，paired 1/1 | device 1/1，paired 1/1 |
| [U26b](prs/U26b-pr.md) · [回执](evidence/pr-verification/U26b/receipt.json) | 通过 | 无 | 离线探针 2/2 · device 13/13 | device 13/13 |
| [U26c](prs/U26c-pr.md) · [回执](evidence/pr-verification/U26c/receipt.json) | 通过 | 无 | 离线探针 2/2 · device 29/29，large 1/1 | device 29/29，large 1/1 |
| [U26e](prs/U26e-pr.md) · [回执](evidence/pr-verification/U26e/receipt.json) | 通过 | 无 | 离线探针 2/2，suite1 离线编译或 IR 6/6 · device 138/138 | device 138/138 |
| [U27a](prs/U27a-pr.md) · [回执](evidence/pr-verification/U27a/receipt.json) | 通过 | 无 | 离线探针 6/6 · device 1/1 | device 1/1 |
| [U33](prs/U33-pr.md) · [回执](evidence/pr-verification/U33/receipt.json) | 通过 | 无 | suite1 主机 JIT 44/44 · launch 98/98 | launch 98/98 |
| [U37](prs/U37-pr.md) · [回执](evidence/pr-verification/U37/receipt.json) | 通过 | U33.patch | 离线探针 4/4 · device 12/12 | device 12/12 |
| [loops](prs/loops-pr.md) · [回执](evidence/pr-verification/loops/receipt.json) | 通过 | 无 | suite3 离线编译或 IR 24/24 · loops 21/21，pool 16/16，plainpool 16/16 | loops 21/21，pool 16/16，plainpool 16/16 |
