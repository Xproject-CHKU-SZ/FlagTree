# [XPU] hvtanh 两个半向量误用余弦

**问题定位**　`trigonometric.xpu` 中，向量函数把两半输入都传给余弦计算。

**问题后果**　直接调用 hvtanh 返回错误的激活值。

**如何修复**　两个半向量都调用 vtanhf，保留原合并顺序。

**修复的依赖关系**　`M174.patch` 可独立应用。raw 数值需配套 `M194.patch`，顺序可换。已有 U05 时需另行适配。

**复现包**　`M174-repro.zip`。运行 `test_raw_target_tanh.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。单独 M174 在 raw 链接阶段失败。仅 M194 可执行但数值 0/3，两者合用后三种精度逐位 3/3。
