# [XPU] 去掉单元素维度后无法推导布局

**问题定位**　`TritonToTritonXPUPass.cpp` 中，共享行号或布尔掩码被直接 reshape，原布局仍被另一使用点依赖。

**问题后果**　二维加载与一维写回并存时编译失败。

**如何修复**　只在目标使用点重建去掉单维的索引，不改变其他使用者。

**修复的依赖关系**　`loops.patch` 可独立应用。已有 D05 完整修订时，避开 `UnrollControl.cpp` 的重叠改动。

**复现包**　`loops-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。原版 reshape 变体 16 项均编译失败。修订后短输入实卡 8/8、长输入编译 8/8。无 reshape 对照同样通过。
