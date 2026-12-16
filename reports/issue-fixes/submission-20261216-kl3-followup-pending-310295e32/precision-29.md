# 29 组的精度和机制核对

下表统计各自 PR 源码树生成 KL3 目标代码的结果。历史范围来自上一版，复用项不累计。新实卡执行为 0。补充路径将低精度输入转成 FP32 后计算并写回，只记录编译。

[逐内核记录](evidence/cases.csv) · [显式转换对照](evidence/promoted.csv) · [历史范围与缺项](evidence/precision-29.csv)

|组|原范围|本次可编译输入|原签名成功数|转 FP32|需要核验|
|---|---|---|---:|---:|---|
|[U26h](receipts/direct/U26h/receipt.json)|FP16、BF16、FP32|FP16×6、BF16×6、FP32×6|18/18|—|按原用例的适用输入、输出和边界复验。|
|[M174](receipts/direct/M174/receipt.json)|FP16、BF16、FP32|FP16×3、BF16×3、FP32×3|9/9|—|普通重载与 raw tanh 分开核对。旧 716 故障不重放。|
|[M188](receipts/direct/M188/receipt.json)|构建与 ABI|FP16×1、BF16×1、FP32×1|3/3|—|仅加载库读写。构建与 ABI 单列，M190 整数回归不能代替本树。|
|[U38](receipts/direct/U38/receipt.json)|FP16、BF16、FP32|FP16×2、BF16×2、FP32×2、I32×2|8/8|—|补 INT32 零填充、描述符展开和写回。NaN 填充仅限浮点。|
|[D05](receipts/direct/D05/receipt.json)|FP16、BF16、FP32|FP16×4、BF16×4、FP32×4|12/12|—|宽 16、32 的前后保护区，含 D03 组合对照。|
|[F17](receipts/direct/F17/receipt.json)|FP32|FP32×2|2/6|4/4|tl.math.exp2 直调仅接收 FP32 / FP64，本修复限定 FP32。补低精度读入并转 FP32 的数值与写回。|
|[F21](receipts/direct/F21/receipt.json)|FP16、BF16、FP32|FP16×2、BF16×2、FP32×2|6/6|—|按原用例的适用输入、输出和边界复验。|
|[F22](receipts/direct/F22/receipt.json)|编译器类型检查|FP16×1、BF16×1、FP32×1|3/3|—|常量广播的 IR 结论和已加载库的读写结果分开。|
|[M09](receipts/direct/M09/receipt.json)|入口名和文件名|FP16×2、BF16×2、FP32×2、I8×2、I16×2、I32×2、I64×2|14/14|—|补 INT8、16、32、64 长入口加载与写回。|
|[M128](receipts/direct/M128/receipt.json)|FP16、BF16、FP32、INT8、INT32、布尔|FP16×2、BF16×2、FP32×2、I1×2、I8×2、I32×2|12/12|—|按原用例的适用输入、输出和边界复验。|
|[M139](receipts/direct/M139/receipt.json)|FP32|FP32×1|1/3|2/2|libdevice.erf 未匹配两种低精度重载。补低精度读入并转 FP32 的数值与写回。|
|[M168](receipts/direct/M168/receipt.json)|编译重试|FP16×1、BF16×1、FP32×1|3/3|—|加载库读写与主机的编译重试断言分开。|
|[M175](receipts/direct/M175/receipt.json)|FP16、BF16、FP32|FP16×6、BF16×6、FP32×6|18/18|—|按原用例的适用输入、输出和边界复验。|
|[M189](receipts/direct/M189/receipt.json)|生成依赖和构建|FP16×1、BF16×1、FP32×1|3/3|—|加载库读写与依赖变更后的冷构建分开。|
|[M197](receipts/direct/M197/receipt.json)|FP16、BF16、FP32|FP16×5、BF16×5、FP32×5|15/15|—|短行及保护区。与 M124 的全组合仍有 6 项汇编断言不满足。|
|[M68](receipts/direct/M68/receipt.json)|FP16、BF16、FP32|FP16×10、BF16×10、FP32×5|25/25|—|按原用例的适用输入、输出和边界复验。|
|[N01](receipts/direct/N01/receipt.json)|FP32|FP32×1|1/1|—|仅适用该 FP32 指数向量指令。计时与数值分别记录。|
|[U05](receipts/direct/U05/receipt.json)|FP32|FP16×1、FP32×1|2/3|1/1|libdevice.tanh 未匹配 BF16 重载。FP16 可以编译。补直接 FP16 和 BF16 读入转 FP32 的边界值、符号零及非有限值。|
|[U07](receipts/direct/U07/receipt.json)|FP32|FP32×3|3/9|6/6|tl.exp 和 sigmoid 内部的 exp 拒绝直接低精度输入。补低精度读入并转 FP32 的数值与写回。|
|[U08a](receipts/direct/U08a/receipt.json)|FP16、BF16、FP32|FP16×1、BF16×1、FP32×1|3/3|—|按原用例的适用输入、输出和边界复验。|
|[U12](receipts/direct/U12/receipt.json)|目标解析|FP16×2、BF16×2、FP32×2、I32×2|8/8|—|补 INT32 输入。目标解析与 FP32 写回分开。|
|[U13](receipts/direct/U13/receipt.json)|FP16、BF16、FP32|FP16×1、BF16×1、FP32×1|3/3|—|核内描述符三种输入。Bias + GELU 暂存仍限定 BF16。|
|[U19](receipts/direct/U19/receipt.json)|FP32|FP32×3|3/9|6/6|sigmoid 内部的 exp 拒绝直接低精度输入。补低精度读入并转 FP32 的数值与写回。|
|[U20](receipts/direct/U20/receipt.json)|FP32|FP16×1、BF16×1、FP32×1|3/3|—|补 FP16、BF16 仿射与无仿射、写回前 FP32、终值及保护区。|
|[U24](receipts/direct/U24/receipt.json)|FP32|FP32×1|1/3|2/2|libdevice.exp2 未匹配两种低精度重载。补低精度读入并转 FP32 的数值与写回。|
|[U26c](receipts/direct/U26c/receipt.json)|FP16、BF16、FP32、INT32|FP16×2、BF16×2、FP32×2、I32×2|8/8|—|按原用例的适用输入、输出和边界复验。|
|[U26e](receipts/direct/U26e/receipt.json)|FP16、BF16、FP32|FP16×6、BF16×6、FP32×6|18/18|—|按原用例的适用输入、输出和边界复验。|
|[U27a](receipts/direct/U27a/receipt.json)|FP16、BF16、FP32|FP16×6、BF16×6、FP32×6|18/18|—|按原用例的适用输入、输出和边界复验。|
|[loops](receipts/direct/loops/receipt.json)|FP16、BF16、FP32|FP16×5、BF16×5、FP32×5、I32×1、I64×1|17/17|—|补低精度池化、整数循环状态、输出掩码和保护区。|
