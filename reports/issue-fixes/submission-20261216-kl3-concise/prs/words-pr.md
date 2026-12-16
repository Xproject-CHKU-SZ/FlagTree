# [BACKEND] XPU 在类型提升前保留取负符号与等宽张量的位型

**问题定位**　`semantic.py` 取负时丢失零符号，`KL3Elementwise.cpp` 把等宽位搬运误作需提升精度的算术。

**问题后果**　不同分块产生不同零符号，16 位重解释改变位型，部分 `arith.bitcast` 无法编译。

**如何修复**　按后端用负零减或乘以负一实现取负，保留纯搬运载荷，将同形、同布局、等位宽的转换规范为 `tt.bitcast`。

**修复的依赖关系**　本 PR 提交 `words-after-U38.patch`。验收顺序为 `F24 → U38-after-rounding → words-after-U38 → jit-after-typed`。末片区分正负零缓存键，勿再叠加 U33 或 U37。

**复现包**　`words-r3-repro.zip`。覆盖位型、取负、指数和正负零。

**本地测试环境与结果**　基线 `c4133920e`，P800 KL3，XPU Release，Python 3.10。缺 JIT 增量时正负零 0/12。完整组合位重解释编译及实卡各 6/6、取负 24/24、指数 18/18、正负零 12/12，共 66/66。
