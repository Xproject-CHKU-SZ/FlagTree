# [BACKEND] Fix SDNN SiLU table lookup and wide-input accuracy

**关联 Issue**　#1651

**问题定位**　【编译与精度问题】首次编译 SiLU 激活函数时可能找不到查表实现。输入范围较宽时，近似误差还会增大。 `compiler.py · make_ewtable` 中，SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。

**问题后果**　首次编译报 KeyError，宽区间查表外推还会增大误差。

**如何修复**　注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。

**修复的依赖关系**　无其他源码修复依赖。SiLU 表项与步长缓存键由 SDNN 后端维护，KL3 FP32 路径不依赖公开 exp2 的性能修复（Issue 稿 U24，PR 稿 U24）。

**复现包**　`U07-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。激活、查表和缓存 35/35。区间 [−3, 3] 内 65,536 个值的最大绝对误差为 1.97×10⁻⁵。

![执行结果（历史验证回执摘录）](../screenshots/U07.png)
