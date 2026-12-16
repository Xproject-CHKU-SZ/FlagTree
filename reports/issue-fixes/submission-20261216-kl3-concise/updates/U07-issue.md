# [XPU] P800 SDNN 缺少 tt.silu 查表函数，SiLU 首次编译失败

**问题定位**　`compiler.py · make_ewtable` 中，SDNN 缺少 tt.silu，查表缓存键也遗漏了插值步长。

**问题后果**　首次编译报 KeyError，宽区间查表外推还会增大误差。

**如何修复**　注册 SiLU，将步长加入缓存键。KL3 的 FP32 路径用 x × sigmoid(x)。

**修复的依赖关系**　#1652 可独立应用，仅修改 XPU 后端。

**复现包**　`U07-repro.zip`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。SiLU 复现用例从 0/2 提升到 2/2。区间 [−3, 3] 内 65,536 个值均通过，最大绝对误差 1.97×10⁻⁵。
