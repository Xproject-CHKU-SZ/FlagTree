# [BACKEND] XPU 在布局分配和循环切片时同步索引、初值与循环状态

**问题定位**　`Legalize.cpp`、`TritonToTritonXPUPass.cpp` 和 `UnrollControl.cpp` 切片后仍复用整宽索引、常量或循环状态。

**问题后果**　广播、掩码池化和 Welford 会出现形状冲突或 SSA 校验失败。

**如何修复**　按使用点重建索引、常量和布局，同步切分循环初值、条件、状态及退出值，限制跨分支替换。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。含循环与两种池化对照。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。索引与归约编译 24/24，循环实卡 21/21。两种池化写法各 16/16，其中短输入实卡 8 项、长输入仅编译 8 项。
