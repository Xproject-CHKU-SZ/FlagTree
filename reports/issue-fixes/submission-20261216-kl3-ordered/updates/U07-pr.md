# [BACKEND] Fix SDNN SiLU table lookup and wide-input accuracy

**问题定位**　`compiler.py · make_ewtable` 中，SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。

**问题后果**　首次编译报 KeyError，宽区间查表外推还会增大误差。

**如何修复**　注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。

**修复的依赖关系**　查表注册、步长缓存键和 FP32 计算可在同一后端修复，无需先改公开 exp2 函数。先在 Issue #1651 补充首次编译和数值反例，再更新 PR #1652，修正 SiLU 查表与精度。

**复现包**　`U07-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。激活、查表和缓存 35/35。区间 [−3, 3] 内 65,536 个值的最大绝对误差为 1.97×10⁻⁵。
