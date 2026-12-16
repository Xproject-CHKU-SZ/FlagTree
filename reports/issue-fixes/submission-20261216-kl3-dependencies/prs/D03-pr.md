# [BACKEND] Cache XPU callable grids by their resolved dimensions

**问题定位**　`jit.py` 在求值前用网格回调对象作缓存键。

**问题后果**　返回相同维度的新回调会触发重复编译。

**如何修复**　绑定参数后只求值一次，用实际网格维度缓存和发射。

**修复的依赖关系**　无独立前置。按实际网格维度缓存回调的逻辑也包含在 JIT 绑定与缓存修复中。

**复现包**　`D03-repro.zip`。运行 `python3 repro.py`。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。网格回归 6/6。预热 8 次只生成 1 个缓存项，回调复用测试通过。
