# 实测精度和适用范围

每行表示该组所有子项的覆盖范围。不同算子、输入和累加类型按实际用例判断。量化后扩为 FP32 计算仅验证该输入集合。计时和构建断言不表示数值精度。未测类型、任意形状、所有舍入模式和完整模型得分均不在通过结论内。

[精度清单](evidence/precision.csv) · [逐用例参数](evidence/parameters.csv) · [执行回执](results.csv)

|组|精度或机制|边界|原套件|扩展项|保留 FP64|
|---|---|---|---|---|---|
|[U26h](checks/U26h.md)|FP16、BF16、FP32|宽 128、256、512，补测 FP32，写入与保护区按位核对|U26h 88/88|precision.U26h 6/6|—|
|[M174](checks/M174.md)|FP16、BF16、FP32|低精度重载、向量直接调用和普通路径。旧版 716 故障未重放|M194 3/3<br>M174 8/8|—|—|
|[M188](checks/M188.md)|构建与 ABI|三种浮点类型做 SDNN 冒烟。五种整数在 M190 回归树验证|—|precision.M188 3/3|—|
|[U38](checks/U38.md)|FP16、BF16、FP32|描述符、嵌套参数和输出写回|U38 40/40|—|—|
|[D03](checks/D03.md)|缓存键|FP16、BF16、FP32 的缓存复用有效，宽 32 在两棵树上均多写 32 项|D03 7/7<br>D03.timing 1/1|precision.D03 0/3|—|
|[D05](checks/D05.md)|FP16、BF16、FP32|短块、扫描、掩码和归约。分项输入类型有别|D05 89/89（空核 18/18）|—|—|
|[F17](checks/F17.md)|FP32|两个块宽。另用 FP16、BF16 量化输入，转 FP32 计算|F17 2/2<br>F17.origin 1/1|precision.F17 4/4|—|
|[F21](checks/F21.md)|FP16、BF16、FP32|含周期读取、位型和保护区|F21 102/102|—|—|
|[F22](checks/F22.md)|编译器类型检查|FP16、BF16、FP32 常量广播 IR，加三种类型实卡运行检查|—|precision.F22 6/6|—|
|[F24](checks/F24.md)|FP16、BF16、FP32、INT8/16/32/64、UINT8|统计、符号与位搬运分项验证。非 SDNN 空核用 M175 单独对照|words 60/60<br>rounding 78/78<br>sdnn 30/45（空核 3/18）（仿射 27/27）<br>sdnn.int 86/86<br>U06 1/1<br>U29c 1/1<br>F24 57/57<br>U33 98/98|—|—|
|[M09](checks/M09.md)|入口名和文件名|三个浮点类型，长入口符号编译、加载和写回|M09 1/1|precision.M09 4/4|—|
|[M124](checks/M124.md)|FP16、BF16、FP32|FP32 原套件通过，BF16 补测通过。FP16 标量通过，向量编译失败|M124 8/8|precision.M124 12/16|—|
|[M128](checks/M128.md)|FP16、BF16、FP32、INT8、INT32、布尔|同址读取、掩码、物理步长与回填|M198 12/12<br>M128 233/233|—|—|
|[M139](checks/M139.md)|FP32|FP16 和 BF16 全部编码扩为 FP32 输入，另核对符号零|M139 1/1<br>M139.paired 1/1|precision.M139 1/1|—|
|[M168](checks/M168.md)|编译重试|IR 与预算用主机断言，三种浮点类型仅核对加载后运行|—|precision.M168 3/3|—|
|[M175](checks/M175.md)|FP16、BF16、FP32|含无效尾部及空核的计数、均值和中心平方和|M175 60/60（空核 18/18）|—|—|
|[M189](checks/M189.md)|生成依赖和构建|冷编译 10 个分析对象，三种浮点类型仅核对加载后运行|—|precision.M189 3/3|—|
|[M197](checks/M197.md)|FP16、BF16、FP32|短行写回、保护区和 6 组写入轨迹|M197 31/31，6 组写入轨迹通过|—|—|
|[M202](checks/M202.md)|5 种 FP8、FP16、BF16、FP32、FP64|解释器执行算术，P800 提供存储。FP64 直传需进程开关|M202.default 4/6<br>extra.M202.exact 4/4|M202.matrix 177/177|M202 6/6|
|[M68](checks/M68.md)|FP16、BF16、FP32|按行分派、类型转换与保护区|M68 25/25|—|—|
|[N01](checks/N01.md)|FP32|私有存储上的向量指数指令与数值|N01 2/2<br>N01.timing 1/1|—|—|
|[U05](checks/U05.md)|FP32|含 FP16、BF16 编码扩为 FP32 后的边界输入|U05 4/4|precision.U05 1/1|—|
|[U07](checks/U07.md)|FP32|SDNN 激活和查表缓存，参考值的精度单独计算|U07 35/35<br>U07.timing 1/1|—|—|
|[U08a](checks/U08a.md)|FP16、BF16、FP32|低精度输入转 FP32，在线 Softmax 分母按 FP32 核对|U08a 1/1|precision.U08a 2/2|—|
|[U09](checks/U09.md)|FP32|现有 TTIR 的等价分支，新增覆盖，基线也通过|U09 6/6|—|—|
|[U12](checks/U12.md)|目标解析|三种浮点输入、两种目标，FP32 写回|U12 1/1|precision.U12 4/4|—|
|[U13](checks/U13.md)|FP16、BF16、FP32|核内描述符分精度测试。Bias + GELU 暂存限定 BF16|U13 1/1<br>U14 8/8|precision.U13 2/2|—|
|[U16](checks/U16.md)|FP16、BF16、FP32、INT32|取址与 SDNN 类型约束，接口需求|U16 42/42|—|—|
|[U19](checks/U19.md)|FP32|连续激活预取及不满足条件时的回退|U19 43/43<br>U19.timing 1/1|—|—|
|[U20](checks/U20.md)|FP32|教程前向，含仿射及无仿射|U20 1/1|—|—|
|[U24](checks/U24.md)|FP32|FP16、BF16 编码扩为 FP32，核对 ULP 和非有限分类|U24 1/1<br>U24.paired 1/1|precision.U24 1/1|—|
|[U26b](checks/U26b.md)|FP16、BF16、FP32|FP16 和 BF16 通过。FP32 的 6 项在写回前编译失败|U26b 13/13|precision.U26b 0/6|—|
|[U26c](checks/U26c.md)|FP16、BF16、FP32、INT32|短复制、零填充、浮点 NaN 与大输入|U26c 29/29<br>U26c.large 1/1|—|—|
|[U26e](checks/U26e.md)|FP16、BF16、FP32|普通及 TLE，列归约与带行距写回|U26e 138/138|—|—|
|[U27a](checks/U27a.md)|FP16、BF16、FP32|两种列宽和一至三阶段流水，FP32 累加|U27a 1/1|precision.U27a 12/12|—|
|[loops](checks/loops.md)|FP16、BF16、FP32|布局与循环状态分项核对。池化为 FP32，掩码另核|loops 53/53|—|—|
